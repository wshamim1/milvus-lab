#!/usr/bin/env python3
"""
IBM watsonx.data with Watson AI Embeddings Example
Demonstrates how to generate embeddings using IBM Watson AI and store them in watsonx.data Milvus.
"""

from pymilvus import connections, Collection, CollectionSchema, FieldSchema, DataType, utility
import os
import sys

try:
    from ibm_watsonx_ai import Credentials
    from ibm_watsonx_ai.foundation_models import Embeddings
except ImportError:
    print("✗ ibm-watsonx-ai library not installed")
    print("  Install with: pip install ibm-watsonx-ai")
    sys.exit(1)


def connect_to_watsonx_milvus():
    """Connect to IBM watsonx.data Milvus service."""
    try:
        host = os.getenv('WATSONX_MILVUS_HOST', 'localhost')
        port = int(os.getenv('WATSONX_MILVUS_PORT', '19530'))
        user = os.getenv('WATSONX_MILVUS_USER', '')
        password = os.getenv('WATSONX_MILVUS_PASSWORD', '')
        secure = os.getenv('WATSONX_MILVUS_SECURE', 'true').lower() == 'true'
        
        conn_params = {
            "host": host,
            "port": port
        }
        
        if user and password:
            conn_params["user"] = user
            conn_params["password"] = password
        
        if secure:
            conn_params["secure"] = True
            server_pem = os.getenv('WATSONX_MILVUS_SERVER_PEM_PATH', '')
            if server_pem:
                conn_params["server_pem_path"] = server_pem
        
        connections.connect(**conn_params)
        print("✓ Connected to watsonx.data Milvus")
        return True
    except Exception as e:
        print(f"✗ Milvus connection failed: {str(e)}")
        return False


def initialize_watson_embeddings():
    """Initialize IBM Watson AI embeddings model."""
    try:
        # Get Watson AI credentials from environment
        api_key = os.getenv('WATSONX_API_KEY')
        project_id = os.getenv('WATSONX_PROJECT_ID')
        url = os.getenv('WATSONX_URL', 'https://us-south.ml.cloud.ibm.com')
        
        if not api_key or not project_id:
            print("✗ Watson AI credentials not found")
            print("\nSet these environment variables:")
            print("  export WATSONX_API_KEY='your-api-key'")
            print("  export WATSONX_PROJECT_ID='your-project-id'")
            print("  export WATSONX_URL='https://us-south.ml.cloud.ibm.com'  # Optional")
            return None
        
        # Create credentials
        credentials = Credentials(
            url=url,
            api_key=api_key
        )
        
        # Initialize embeddings model
        # Using IBM Granite embedding model
        embeddings = Embeddings(
            model_id="ibm/granite-embedding-278m-multilingual",
            credentials=credentials,
            project_id=project_id
        )
        
        print("✓ Watson AI embeddings initialized")
        print(f"  Model: ibm/granite-embedding-278m-multilingual")
        print(f"  URL: {url}")
        
        return embeddings
    except Exception as e:
        print(f"✗ Failed to initialize Watson AI: {str(e)}")
        return None


def get_watson_embedding(embeddings_model, text):
    """
    Generate embedding for text using Watson AI.
    
    Args:
        embeddings_model: Watson AI embeddings model
        text: Text to embed
    
    Returns:
        List of floats representing the embedding
    """
    try:
        # Generate embedding
        result = embeddings_model.embed_documents([text])
        embedding = result[0]
        return embedding
    except Exception as e:
        print(f"✗ Failed to generate embedding: {str(e)}")
        return None


def create_watsonx_collection(collection_name="watsonx_embeddings", dim=768):
    """Create a collection for storing Watson AI embeddings.
    
    Note: IBM Granite embedding model produces 768-dimensional vectors.
    """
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
            FieldSchema(name="source", dtype=DataType.VARCHAR, max_length=100),
            FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=100)
        ]
        
        schema = CollectionSchema(
            fields=fields,
            description="Collection for Watson AI embeddings in watsonx.data"
        )
        
        collection = Collection(name=collection_name, schema=schema)
        print(f"✓ Created collection '{collection_name}' in watsonx.data")
        
        return collection
    except Exception as e:
        print(f"✗ Failed to create collection: {str(e)}")
        return None


def insert_texts_with_watson_embeddings(collection, texts, sources, categories, embeddings_model):
    """
    Generate Watson AI embeddings for texts and insert into watsonx.data Milvus.
    
    Args:
        collection: Milvus collection
        texts: List of text strings
        sources: List of source identifiers
        categories: List of categories
        embeddings_model: Watson AI embeddings model
    """
    try:
        print(f"\nGenerating Watson AI embeddings for {len(texts)} texts...")
        
        embeddings = []
        for i, text in enumerate(texts):
            print(f"  Processing text {i+1}/{len(texts)}...", end=" ")
            
            embedding = get_watson_embedding(embeddings_model, text)
            
            if embedding:
                embeddings.append(embedding)
                print("✓")
            else:
                print("✗ Failed")
                return None
        
        # Prepare data for insertion
        data = [
            texts,
            embeddings,
            sources,
            categories
        ]
        
        # Insert into watsonx.data Milvus
        print(f"\nInserting {len(texts)} entries into watsonx.data...")
        result = collection.insert(data)
        collection.flush()
        
        print(f"✓ Inserted {result.insert_count} entries")
        return result
    except Exception as e:
        print(f"✗ Failed to insert data: {str(e)}")
        return None


def search_similar_texts(collection, query_text, embeddings_model, top_k=3):
    """
    Search for similar texts using Watson AI embeddings.
    
    Args:
        collection: Milvus collection
        query_text: Query text
        embeddings_model: Watson AI embeddings model
        top_k: Number of results to return
    """
    try:
        print(f"\nSearching for texts similar to: '{query_text}'")
        
        # Generate query embedding using Watson AI
        query_embedding = get_watson_embedding(embeddings_model, query_text)
        
        if not query_embedding:
            print("✗ Failed to generate query embedding")
            return None
        
        # Create index if not exists
        if not collection.has_index():
            print("Creating index...")
            collection.create_index(
                field_name="embedding",
                index_params={
                    "metric_type": "COSINE",  # Cosine similarity
                    "index_type": "IVF_FLAT",
                    "params": {"nlist": 128}
                }
            )
            print("✓ Index created")
        
        # Load collection
        print("Loading collection...")
        collection.load()
        print("✓ Collection loaded")
        
        # Get collection stats
        stats = collection.num_entities
        print(f"Collection has {stats} entities")
        
        # Search
        search_params = {"metric_type": "COSINE", "params": {"nprobe": 10}}
        results = collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=["text", "source", "category"]
        )
        
        # Display results
        print(f"\n✓ Found {len(results[0])} similar texts:")
        for i, hit in enumerate(results[0]):
            print(f"\n  {i+1}. Similarity Score: {hit.distance:.4f}")
            print(f"     Category: {hit.entity.get('category')}")
            print(f"     Source: {hit.entity.get('source')}")
            print(f"     Text: {hit.entity.get('text')[:150]}...")
        
        return results
    except Exception as e:
        print(f"✗ Search failed: {str(e)}")
        return None


def main():
    """Main function to demonstrate Watson AI embeddings with watsonx.data."""
    print("="*60)
    print("IBM watsonx.data with Watson AI Embeddings")
    print("="*60)
    
    # Connect to watsonx.data Milvus
    print("\n--- Connecting to watsonx.data Milvus ---")
    if not connect_to_watsonx_milvus():
        sys.exit(1)
    
    # Initialize Watson AI embeddings
    print("\n--- Initializing Watson AI Embeddings ---")
    embeddings_model = initialize_watson_embeddings()
    
    if not embeddings_model:
        sys.exit(1)
    
    # Create collection
    print("\n--- Creating Collection in watsonx.data ---")
    collection = create_watsonx_collection("watson_ai_embeddings", dim=768)
    
    if not collection:
        sys.exit(1)
    
    # Sample texts about IBM and AI
    sample_texts = [
        "IBM Watson is an AI platform that provides machine learning and natural language processing capabilities.",
        "watsonx.data is IBM's data lakehouse solution that combines the best of data warehouses and data lakes.",
        "IBM Cloud provides enterprise-grade cloud computing services with AI and data analytics capabilities.",
        "Machine learning models can be trained and deployed using IBM Watson Studio.",
        "watsonx.ai offers foundation models and generative AI capabilities for enterprise applications.",
        "Data governance and security are critical features of IBM's watsonx platform.",
        "IBM Db2 is a relational database management system optimized for AI and analytics workloads.",
        "The watsonx platform integrates AI, data, and governance in a unified solution."
    ]
    
    sources = [f"ibm_doc_{i}" for i in range(len(sample_texts))]
    categories = ["AI", "Data", "Cloud", "ML", "GenAI", "Governance", "Database", "Platform"]
    
    # Insert texts with Watson AI embeddings
    print("\n--- Generating and Inserting Watson AI Embeddings ---")
    insert_texts_with_watson_embeddings(
        collection,
        sample_texts,
        sources,
        categories,
        embeddings_model
    )
    
    # Search for similar texts
    print("\n--- Semantic Search with Watson AI ---")
    query = "What is IBM's AI and data platform?"
    search_similar_texts(
        collection,
        query,
        embeddings_model,
        top_k=3
    )
    
    print("\n" + "="*60)
    print("Watson AI embeddings example completed!")
    print("="*60)
    print("\nCollection 'watson_ai_embeddings' created in watsonx.data")
    print("with Watson AI generated embeddings.")


if __name__ == "__main__":
    main()

