#!/usr/bin/env python3
"""
Milvus with Groq Embeddings Example
Demonstrates how to generate embeddings using Groq API and store them in Milvus.
"""

from pymilvus import connections, Collection, CollectionSchema, FieldSchema, DataType, utility
import os
import sys

try:
    from groq import Groq
except ImportError:
    print("✗ Groq library not installed. Install it with: pip install groq")
    sys.exit(1)


def connect_to_milvus():
    """Connect to Milvus."""
    try:
        connections.connect(host='localhost', port='19530')
        print("✓ Connected to Milvus")
        return True
    except Exception as e:
        print(f"✗ Milvus connection failed: {str(e)}")
        return False


def initialize_groq_client():
    """Initialize Groq client with API key."""
    try:
        # Get API key from environment variable
        api_key = os.getenv('GROQ_API_KEY')
        
        if not api_key:
            print("✗ GROQ_API_KEY environment variable not set")
            print("\nTo set it:")
            print("  export GROQ_API_KEY='your-api-key-here'")
            print("\nGet your API key from: https://console.groq.com/keys")
            return None
        
        client = Groq(api_key=api_key)
        print("✓ Groq client initialized")
        return client
    except Exception as e:
        print(f"✗ Failed to initialize Groq client: {str(e)}")
        return None


def get_embedding(client, text, model="llama-3.3-70b-versatile"):
    """
    Generate embedding for text using Groq.
    
    Note: Groq doesn't have a dedicated embedding model yet, so we'll use
    the chat completion to generate a semantic representation.
    For production, consider using dedicated embedding models from OpenAI, Cohere, etc.
    
    Args:
        client: Groq client
        text: Text to embed
        model: Model to use
    
    Returns:
        List of floats representing the embedding
    """
    try:
        # For demonstration, we'll create a simple embedding using Groq's response
        # In production, use a proper embedding model
        response = client.chat.completions.create(
            messages=[{
                "role": "system",
                "content": "Generate a semantic summary of the following text in exactly 10 key concepts, separated by commas."
            }, {
                "role": "user",
                "content": text
            }],
            model=model,
            temperature=0.1,
            max_tokens=100
        )
        
        # Convert response to a simple embedding (this is a simplified approach)
        # In production, use proper embedding models
        summary = response.choices[0].message.content
        
        # Create a simple hash-based embedding (for demonstration)
        # In production, use actual embedding models
        embedding = [float(hash(word) % 1000) / 1000.0 for word in summary.split()[:128]]
        
        # Pad or truncate to exactly 128 dimensions
        while len(embedding) < 128:
            embedding.append(0.0)
        embedding = embedding[:128]
        
        return embedding
    except Exception as e:
        print(f"✗ Failed to generate embedding: {str(e)}")
        return None


def get_embedding_alternative(text, dim=128):
    """
    Alternative: Generate embedding using sentence-transformers (recommended for production).
    
    Install with: pip install sentence-transformers
    """
    try:
        from sentence_transformers import SentenceTransformer
        
        # Load model (first time will download)
        model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Generate embedding
        embedding = model.encode(text).tolist()
        
        # Ensure correct dimension
        if len(embedding) > dim:
            embedding = embedding[:dim]
        elif len(embedding) < dim:
            embedding.extend([0.0] * (dim - len(embedding)))
        
        return embedding
    except ImportError:
        print("⚠ sentence-transformers not installed")
        print("  Install with: pip install sentence-transformers")
        return None
    except Exception as e:
        print(f"✗ Failed to generate embedding: {str(e)}")
        return None


def create_text_collection(collection_name="text_embeddings", dim=128):
    """Create a collection for storing text embeddings."""
    try:
        # Drop if exists
        if utility.has_collection(collection_name):
            utility.drop_collection(collection_name)
            print(f"⚠ Dropped existing collection '{collection_name}'")
        
        # Define schema
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=2000),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=dim),
            FieldSchema(name="source", dtype=DataType.VARCHAR, max_length=100)
        ]
        
        schema = CollectionSchema(
            fields=fields,
            description="Collection for text embeddings generated by Groq"
        )
        
        collection = Collection(name=collection_name, schema=schema)
        print(f"✓ Created collection '{collection_name}'")
        
        return collection
    except Exception as e:
        print(f"✗ Failed to create collection: {str(e)}")
        return None


def insert_text_with_embeddings(collection, texts, sources, use_groq=True, groq_client=None):
    """
    Generate embeddings for texts and insert into Milvus.
    
    Args:
        collection: Milvus collection
        texts: List of text strings
        sources: List of source identifiers
        use_groq: Whether to use Groq (if False, uses sentence-transformers)
        groq_client: Groq client instance
    """
    try:
        print(f"\nGenerating embeddings for {len(texts)} texts...")
        
        embeddings = []
        for i, text in enumerate(texts):
            print(f"  Processing text {i+1}/{len(texts)}...", end=" ")
            
            if use_groq and groq_client:
                embedding = get_embedding(groq_client, text)
            else:
                embedding = get_embedding_alternative(text)
            
            if embedding:
                embeddings.append(embedding)
                print("✓")
            else:
                print("✗ Failed, using zero vector")
                embeddings.append([0.0] * 128)
        
        # Prepare data for insertion
        data = [
            texts,
            embeddings,
            sources
        ]
        
        # Insert into Milvus
        print(f"\nInserting {len(texts)} entries into Milvus...")
        result = collection.insert(data)
        collection.flush()
        
        print(f"✓ Inserted {result.insert_count} entries")
        return result
    except Exception as e:
        print(f"✗ Failed to insert data: {str(e)}")
        return None


def search_similar_texts(collection, query_text, top_k=3, use_groq=True, groq_client=None):
    """
    Search for similar texts using semantic search.
    
    Args:
        collection: Milvus collection
        query_text: Query text
        top_k: Number of results to return
        use_groq: Whether to use Groq for query embedding
        groq_client: Groq client instance
    """
    try:
        print(f"\nSearching for texts similar to: '{query_text}'")
        
        # Generate query embedding
        if use_groq and groq_client:
            query_embedding = get_embedding(groq_client, query_text)
        else:
            query_embedding = get_embedding_alternative(query_text)
        
        if not query_embedding:
            print("✗ Failed to generate query embedding")
            return None
        
        # Create index if not exists
        if not collection.has_index():
            print("Creating index...")
            collection.create_index(
                field_name="embedding",
                index_params={
                    "metric_type": "L2",
                    "index_type": "IVF_FLAT",
                    "params": {"nlist": 128}
                }
            )
        
        # Load collection
        collection.load()
        
        # Search
        search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
        results = collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=["text", "source"]
        )
        
        # Display results
        print(f"\n✓ Found {len(results[0])} similar texts:")
        for i, hit in enumerate(results[0]):
            print(f"\n  {i+1}. Distance: {hit.distance:.4f}")
            print(f"     Source: {hit.entity.get('source')}")
            print(f"     Text: {hit.entity.get('text')[:100]}...")
        
        return results
    except Exception as e:
        print(f"✗ Search failed: {str(e)}")
        return None


def main():
    """Main function to demonstrate Groq embeddings with Milvus."""
    print("="*60)
    print("Milvus with Groq Embeddings Example")
    print("="*60)
    
    # Connect to Milvus
    if not connect_to_milvus():
        sys.exit(1)
    
    # Initialize Groq client
    print("\n--- Initializing Groq ---")
    groq_client = initialize_groq_client()
    use_groq = groq_client is not None
    
    if not use_groq:
        print("\n⚠ Falling back to sentence-transformers for embeddings")
        print("  This is actually recommended for production use!")
    
    # Create collection
    print("\n--- Creating Collection ---")
    collection = create_text_collection("groq_text_embeddings", dim=128)
    
    if not collection:
        sys.exit(1)
    
    # Sample texts to embed
    sample_texts = [
        "Machine learning is a subset of artificial intelligence that focuses on data and algorithms.",
        "Python is a high-level programming language known for its simplicity and readability.",
        "Vector databases like Milvus are designed for similarity search and AI applications.",
        "Natural language processing enables computers to understand and generate human language.",
        "Deep learning uses neural networks with multiple layers to learn from data.",
        "Cloud computing provides on-demand access to computing resources over the internet.",
        "Kubernetes is an open-source container orchestration platform for automating deployment.",
        "Data science combines statistics, programming, and domain expertise to extract insights."
    ]
    
    sources = [f"doc_{i}" for i in range(len(sample_texts))]
    
    # Insert texts with embeddings
    print("\n--- Generating and Inserting Embeddings ---")
    insert_text_with_embeddings(
        collection,
        sample_texts,
        sources,
        use_groq=use_groq,
        groq_client=groq_client
    )
    
    # Search for similar texts
    print("\n--- Semantic Search ---")
    query = "What is AI and machine learning?"
    search_similar_texts(
        collection,
        query,
        top_k=3,
        use_groq=use_groq,
        groq_client=groq_client
    )
    
    print("\n" + "="*60)
    print("Groq embeddings example completed!")
    print("="*60)
    print("\nCollection 'groq_text_embeddings' created with sample data.")
    print("Try modifying the sample texts and queries to experiment!")


if __name__ == "__main__":
    main()

