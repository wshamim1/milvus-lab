#!/usr/bin/env python3
"""
Milvus Insert Data Example
Demonstrates how to insert vectors and data into a collection.
"""

from pymilvus import connections, Collection, CollectionSchema, FieldSchema, DataType, utility
import random
import sys


def connect():
    """Connect to Milvus."""
    try:
        connections.connect(host='localhost', port='19530')
        print("✓ Connected to Milvus")
        return True
    except Exception as e:
        print(f"✗ Connection failed: {str(e)}")
        return False


def create_sample_collection(collection_name="sample_data", dim=128):
    """Create a sample collection for data insertion."""
    try:
        # Drop if exists
        if utility.has_collection(collection_name):
            utility.drop_collection(collection_name)
            print(f"⚠ Dropped existing collection '{collection_name}'")
        
        # Define schema
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=False),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=dim),
            FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=100),
            FieldSchema(name="score", dtype=DataType.FLOAT)
        ]
        
        schema = CollectionSchema(fields=fields, description="Sample collection for data insertion")
        collection = Collection(name=collection_name, schema=schema)
        
        print(f"✓ Created collection '{collection_name}'")
        return collection
    except Exception as e:
        print(f"✗ Failed to create collection: {str(e)}")
        return None


def generate_sample_data(num_entities, dim=128):
    """
    Generate sample data for insertion.
    
    Args:
        num_entities: Number of entities to generate
        dim: Vector dimension
    
    Returns:
        List of data arrays [ids, embeddings, categories, scores]
    """
    print(f"\nGenerating {num_entities} sample entities...")
    
    # Generate IDs
    ids = list(range(num_entities))
    
    # Generate random embeddings
    embeddings = [[random.random() for _ in range(dim)] for _ in range(num_entities)]
    
    # Generate categories
    categories = [random.choice(['electronics', 'books', 'clothing', 'food', 'toys']) 
                  for _ in range(num_entities)]
    
    # Generate scores
    scores = [random.uniform(0.0, 100.0) for _ in range(num_entities)]
    
    print(f"✓ Generated sample data")
    print(f"  - IDs: {num_entities} integers")
    print(f"  - Embeddings: {num_entities} x {dim} vectors")
    print(f"  - Categories: {set(categories)}")
    print(f"  - Scores: range [{min(scores):.2f}, {max(scores):.2f}]")
    
    return [ids, embeddings, categories, scores]


def insert_data(collection, data):
    """
    Insert data into collection.
    
    Args:
        collection: Collection object
        data: List of data arrays
    
    Returns:
        Insert result
    """
    try:
        print(f"\nInserting data into '{collection.name}'...")
        
        # Insert data
        insert_result = collection.insert(data)
        
        # Flush to ensure data is persisted
        collection.flush()
        
        print(f"✓ Inserted {insert_result.insert_count} entities")
        print(f"  - Primary keys: {insert_result.primary_keys[:5]}... (showing first 5)")
        
        return insert_result
    except Exception as e:
        print(f"✗ Failed to insert data: {str(e)}")
        return None


def insert_batch_data(collection, batch_size=100, num_batches=5, dim=128):
    """
    Insert data in batches.
    
    Args:
        collection: Collection object
        batch_size: Number of entities per batch
        num_batches: Number of batches to insert
        dim: Vector dimension
    """
    try:
        print(f"\nInserting data in {num_batches} batches of {batch_size} entities each...")
        
        total_inserted = 0
        for i in range(num_batches):
            # Generate batch data
            start_id = i * batch_size
            ids = list(range(start_id, start_id + batch_size))
            embeddings = [[random.random() for _ in range(dim)] for _ in range(batch_size)]
            categories = [random.choice(['electronics', 'books', 'clothing', 'food', 'toys']) 
                         for _ in range(batch_size)]
            scores = [random.uniform(0.0, 100.0) for _ in range(batch_size)]
            
            # Insert batch
            batch_data = [ids, embeddings, categories, scores]
            result = collection.insert(batch_data)
            total_inserted += result.insert_count
            
            print(f"  Batch {i+1}/{num_batches}: Inserted {result.insert_count} entities")
        
        # Flush all batches
        collection.flush()
        
        print(f"✓ Total inserted: {total_inserted} entities")
        return total_inserted
    except Exception as e:
        print(f"✗ Failed to insert batch data: {str(e)}")
        return 0


def verify_insertion(collection):
    """Verify data insertion by checking entity count."""
    try:
        count = collection.num_entities
        print(f"\n✓ Collection '{collection.name}' now contains {count} entities")
        return count
    except Exception as e:
        print(f"✗ Failed to verify insertion: {str(e)}")
        return 0


def main():
    """Main function to demonstrate data insertion."""
    print("="*60)
    print("Milvus Insert Data Example")
    print("="*60)
    
    # Connect to Milvus
    if not connect():
        sys.exit(1)
    
    # Create collection
    print("\n--- Creating Collection ---")
    collection = create_sample_collection("insert_demo", dim=128)
    
    if not collection:
        sys.exit(1)
    
    # Example 1: Insert single batch
    print("\n--- Example 1: Single Batch Insert ---")
    data = generate_sample_data(num_entities=50, dim=128)
    insert_data(collection, data)
    verify_insertion(collection)
    
    # Example 2: Insert multiple batches
    print("\n--- Example 2: Multiple Batch Insert ---")
    insert_batch_data(collection, batch_size=20, num_batches=3, dim=128)
    verify_insertion(collection)
    
    # Final stats
    print("\n--- Final Collection Stats ---")
    print(f"Collection: {collection.name}")
    print(f"Total entities: {collection.num_entities}")
    print(f"Schema fields: {[field.name for field in collection.schema.fields]}")
    
    print("\n" + "="*60)
    print("Data insertion example completed!")
    print("="*60)
    print("\nNote: Collection 'insert_demo' has been created with sample data.")
    print("Run the search example next to query this data!")


if __name__ == "__main__":
    main()

