#!/usr/bin/env python3
"""
watsonx.data Collection Manager Example
Demonstrates collection management in IBM watsonx.data Milvus.
"""

from pymilvus import Collection, CollectionSchema, FieldSchema, DataType, utility
import sys
from watsonx_helper import connect_watsonx, disconnect_watsonx


def create_collection(collection_name, dim=384):
    """Create a new collection in watsonx.data."""
    try:
        if utility.has_collection(collection_name):
            print(f"⚠ Collection '{collection_name}' already exists")
            return Collection(collection_name)
        
        # Define fields
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=False),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=dim),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=1000),
            FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=100)
        ]
        
        schema = CollectionSchema(
            fields=fields,
            description=f"watsonx.data collection with {dim}-dimensional vectors"
        )
        
        collection = Collection(name=collection_name, schema=schema)
        print(f"✓ Created collection '{collection_name}' in watsonx.data")
        print(f"  - Vector dimension: {dim}")
        print(f"  - Fields: id, embedding, text, category")
        
        return collection
    except Exception as e:
        print(f"✗ Failed to create collection: {str(e)}")
        return None


def list_collections():
    """List all collections in watsonx.data."""
    try:
        collections = utility.list_collections()
        print(f"\nTotal collections in watsonx.data: {len(collections)}")
        
        if collections:
            for col_name in collections:
                col = Collection(col_name)
                print(f"\n  Collection: {col_name}")
                print(f"    - Entities: {col.num_entities}")
                print(f"    - Description: {col.description}")
                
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


def drop_collection(collection_name):
    """Drop a collection from watsonx.data."""
    try:
        if not utility.has_collection(collection_name):
            print(f"⚠ Collection '{collection_name}' does not exist")
            return False
        
        utility.drop_collection(collection_name)
        print(f"✓ Dropped collection '{collection_name}' from watsonx.data")
        return True
    except Exception as e:
        print(f"✗ Failed to drop collection: {str(e)}")
        return False


def main():
    """Main function."""
    print("="*60)
    print("watsonx.data Collection Manager Example")
    print("="*60)
    
    # Connect to watsonx.data
    if not connect_watsonx():
        sys.exit(1)
    
    # List existing collections
    print("\n--- Existing Collections ---")
    list_collections()
    
    # Create a new collection
    print("\n--- Creating New Collection ---")
    collection_name = "watsonx_demo_collection"
    collection = create_collection(collection_name, dim=384)
    
    if collection:
        # List all collections again
        print("\n--- Updated Collection List ---")
        list_collections()
        
        # Uncomment to clean up
        # print("\n--- Cleaning Up ---")
        # drop_collection(collection_name)
    
    # Disconnect
    disconnect_watsonx()
    
    print("\n" + "="*60)
    print("Collection management example completed!")
    print("="*60)


if __name__ == "__main__":
    main()
