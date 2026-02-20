#!/usr/bin/env python3
"""
Milvus Collection Manager Example
Demonstrates how to create, list, and manage collections.
"""

from pymilvus import connections, Collection, CollectionSchema, FieldSchema, DataType, utility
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


def create_collection(collection_name, dim=128):
    """
    Create a new collection with vector field.
    
    Args:
        collection_name: Name of the collection
        dim: Dimension of the vector field
    
    Returns:
        Collection object or None
    """
    try:
        # Check if collection already exists
        if utility.has_collection(collection_name):
            print(f"⚠ Collection '{collection_name}' already exists")
            return Collection(collection_name)
        
        # Define fields
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=False),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=dim),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=512)
        ]
        
        # Create schema
        schema = CollectionSchema(
            fields=fields,
            description=f"Example collection with {dim}-dimensional vectors"
        )
        
        # Create collection
        collection = Collection(name=collection_name, schema=schema)
        print(f"✓ Created collection '{collection_name}'")
        print(f"  - Vector dimension: {dim}")
        print(f"  - Fields: id, embedding, text")
        
        return collection
    except Exception as e:
        print(f"✗ Failed to create collection: {str(e)}")
        return None


def list_collections():
    """List all collections in Milvus."""
    try:
        collections = utility.list_collections()
        print(f"\nTotal collections: {len(collections)}")
        
        if collections:
            for col_name in collections:
                col = Collection(col_name)
                print(f"\n  Collection: {col_name}")
                print(f"    - Entities: {col.num_entities}")
                print(f"    - Description: {col.description}")
                
                # Get schema info
                schema = col.schema
                print(f"    - Fields:")
                for field in schema.fields:
                    field_info = f"      • {field.name} ({field.dtype.name})"
                    if field.dtype == DataType.FLOAT_VECTOR:
                        field_info += f" [dim={field.params.get('dim', 'N/A')}]"
                    if field.is_primary:
                        field_info += " [PRIMARY]"
                    print(field_info)
        else:
            print("  (No collections found)")
        
        return collections
    except Exception as e:
        print(f"✗ Failed to list collections: {str(e)}")
        return []


def get_collection_stats(collection_name):
    """Get detailed statistics for a collection."""
    try:
        if not utility.has_collection(collection_name):
            print(f"✗ Collection '{collection_name}' does not exist")
            return None
        
        collection = Collection(collection_name)
        
        print(f"\nCollection Statistics: {collection_name}")
        print(f"  - Total entities: {collection.num_entities}")
        print(f"  - Description: {collection.description}")
        
        # Get indexes
        indexes = collection.indexes
        if indexes:
            print(f"  - Indexes:")
            for idx in indexes:
                print(f"      • Field: {idx.field_name}")
                print(f"        Type: {idx.params.get('index_type', 'N/A')}")
                print(f"        Metric: {idx.params.get('metric_type', 'N/A')}")
        else:
            print(f"  - Indexes: None")
        
        return collection
    except Exception as e:
        print(f"✗ Failed to get collection stats: {str(e)}")
        return None


def drop_collection(collection_name):
    """Drop a collection."""
    try:
        if not utility.has_collection(collection_name):
            print(f"⚠ Collection '{collection_name}' does not exist")
            return False
        
        utility.drop_collection(collection_name)
        print(f"✓ Dropped collection '{collection_name}'")
        return True
    except Exception as e:
        print(f"✗ Failed to drop collection: {str(e)}")
        return False


def main():
    """Main function to demonstrate collection management."""
    print("="*60)
    print("Milvus Collection Manager Example")
    print("="*60)
    
    # Connect to Milvus
    if not connect():
        sys.exit(1)
    
    # List existing collections
    print("\n--- Existing Collections ---")
    list_collections()
    
    # Create a new collection
    print("\n--- Creating New Collection ---")
    collection_name = "demo_collection"
    collection = create_collection(collection_name, dim=128)
    
    if collection:
        # Get collection stats
        print("\n--- Collection Statistics ---")
        get_collection_stats(collection_name)
        
        # List all collections again
        print("\n--- Updated Collection List ---")
        list_collections()
        
        # Clean up (optional - uncomment to drop the collection)
        # print("\n--- Cleaning Up ---")
        # drop_collection(collection_name)
    
    print("\n" + "="*60)
    print("Collection management example completed!")
    print("="*60)


if __name__ == "__main__":
    main()

