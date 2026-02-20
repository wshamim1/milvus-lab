#!/usr/bin/env python3
"""
watsonx.data Insert and Search Example
Demonstrates data insertion and semantic search in IBM watsonx.data Milvus.
"""

from pymilvus import Collection, CollectionSchema, FieldSchema, DataType, utility
import random
import sys
from watsonx_helper import connect_watsonx, disconnect_watsonx


def create_sample_collection(collection_name="watsonx_data_demo", dim=384):
    """Create a sample collection for watsonx.data."""
    try:
        if utility.has_collection(collection_name):
            utility.drop_collection(collection_name)
            print(f"⚠ Dropped existing collection '{collection_name}'")
        
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=False),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=dim),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=1000),
            FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=100),
            FieldSchema(name="score", dtype=DataType.FLOAT)
        ]
        
        schema = CollectionSchema(fields=fields, description="watsonx.data demo collection")
        collection = Collection(name=collection_name, schema=schema)
        
        print(f"✓ Created collection '{collection_name}' in watsonx.data")
        return collection
    except Exception as e:
        print(f"✗ Failed to create collection: {str(e)}")
        return None


def insert_sample_data(collection, num_entities=50, dim=384):
    """Insert sample data into watsonx.data collection."""
    try:
        print(f"\nInserting {num_entities} sample entities into watsonx.data...")
        
        # Generate sample data
        ids = list(range(num_entities))
        embeddings = [[random.random() for _ in range(dim)] for _ in range(num_entities)]
        texts = [f"IBM watsonx.data document {i}: AI and data analytics platform" for i in range(num_entities)]
        categories = [random.choice(['AI', 'Data', 'Analytics', 'Cloud', 'ML']) for _ in range(num_entities)]
        scores = [random.uniform(0.0, 100.0) for _ in range(num_entities)]
        
        # Insert data
        data = [ids, embeddings, texts, categories, scores]
        result = collection.insert(data)
        collection.flush()
        
        print(f"✓ Inserted {result.insert_count} entities into watsonx.data")
        return result
    except Exception as e:
        print(f"✗ Failed to insert data: {str(e)}")
        return None


def create_index_and_load(collection):
    """Create index and load collection for search."""
    try:
        print("\nCreating index in watsonx.data...")
        collection.create_index(
            field_name="embedding",
            index_params={
                "metric_type": "COSINE",
                "index_type": "IVF_FLAT",
                "params": {"nlist": 128}
            }
        )
        print("✓ Index created")
        
        print("Loading collection into memory...")
        collection.load()
        print("✓ Collection loaded")
        
        return True
    except Exception as e:
        print(f"✗ Failed to create index/load: {str(e)}")
        return False


def search_vectors(collection, query_vectors, top_k=5):
    """Perform vector similarity search in watsonx.data."""
    try:
        print(f"\nPerforming vector search in watsonx.data...")
        print(f"  - Query vectors: {len(query_vectors)}")
        print(f"  - Top K: {top_k}")
        
        search_params = {"metric_type": "COSINE", "params": {"nprobe": 10}}
        
        results = collection.search(
            data=query_vectors,
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=["text", "category", "score"]
        )
        
        print(f"✓ Search completed")
        
        for i, hits in enumerate(results):
            print(f"\n  Query {i+1} - Top {len(hits)} results:")
            for j, hit in enumerate(hits):
                print(f"    {j+1}. ID: {hit.id}, Similarity: {hit.distance:.4f}")
                print(f"       Category: {hit.entity.get('category')}, Score: {hit.entity.get('score'):.2f}")
                print(f"       Text: {hit.entity.get('text')[:80]}...")
        
        return results
    except Exception as e:
        print(f"✗ Search failed: {str(e)}")
        return None


def filtered_search(collection, query_vectors, filter_expr, top_k=3):
    """Perform filtered vector search in watsonx.data."""
    try:
        print(f"\nPerforming filtered search in watsonx.data...")
        print(f"  - Filter: {filter_expr}")
        print(f"  - Top K: {top_k}")
        
        search_params = {"metric_type": "COSINE", "params": {"nprobe": 10}}
        
        results = collection.search(
            data=query_vectors,
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            expr=filter_expr,
            output_fields=["text", "category", "score"]
        )
        
        print(f"✓ Filtered search completed")
        
        for i, hits in enumerate(results):
            print(f"\n  Query {i+1} - Top {len(hits)} filtered results:")
            for j, hit in enumerate(hits):
                print(f"    {j+1}. ID: {hit.id}, Similarity: {hit.distance:.4f}")
                print(f"       Category: {hit.entity.get('category')}, Score: {hit.entity.get('score'):.2f}")
        
        return results
    except Exception as e:
        print(f"✗ Filtered search failed: {str(e)}")
        return None


def main():
    """Main function."""
    print("="*60)
    print("watsonx.data Insert and Search Example")
    print("="*60)
    
    # Connect to watsonx.data
    if not connect_watsonx():
        sys.exit(1)
    
    # Create collection
    print("\n--- Creating Collection ---")
    collection = create_sample_collection("watsonx_insert_demo", dim=384)
    
    if not collection:
        sys.exit(1)
    
    # Insert data
    print("\n--- Inserting Data ---")
    insert_sample_data(collection, num_entities=100, dim=384)
    
    # Create index and load
    print("\n--- Preparing for Search ---")
    if not create_index_and_load(collection):
        sys.exit(1)
    
    # Generate query vectors
    query_vectors = [[random.random() for _ in range(384)] for _ in range(2)]
    
    # Basic search
    print("\n--- Basic Vector Search ---")
    search_vectors(collection, query_vectors, top_k=5)
    
    # Filtered search
    print("\n--- Filtered Search (category='AI' and score > 50) ---")
    filtered_search(collection, query_vectors, filter_expr='category == "AI" and score > 50', top_k=3)
    
    # Final stats
    print("\n--- Collection Statistics ---")
    print(f"Collection: {collection.name}")
    print(f"Total entities: {collection.num_entities}")
    
    # Disconnect
    disconnect_watsonx()
    
    print("\n" + "="*60)
    print("Insert and search example completed!")
    print("="*60)


if __name__ == "__main__":
    main()

