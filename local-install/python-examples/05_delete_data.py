#!/usr/bin/env python3
"""
Milvus Delete Data Example
Demonstrates how to delete entities from a collection.
"""

from pymilvus import connections, Collection, utility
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


def delete_by_ids(collection, ids):
    """
    Delete entities by their IDs.
    
    Args:
        collection: Collection object
        ids: List of entity IDs to delete
    """
    try:
        print(f"\nDeleting entities with IDs: {ids}")
        
        # Get count before deletion
        count_before = collection.num_entities
        
        # Delete entities
        expr = f"id in {ids}"
        collection.delete(expr)
        
        # Flush to ensure deletion is persisted
        collection.flush()
        
        # Get count after deletion
        count_after = collection.num_entities
        deleted_count = count_before - count_after
        
        print(f"✓ Deletion completed")
        print(f"  - Entities before: {count_before}")
        print(f"  - Entities after: {count_after}")
        print(f"  - Deleted: {deleted_count}")
        
        return deleted_count
    except Exception as e:
        print(f"✗ Deletion failed: {str(e)}")
        return 0


def delete_by_filter(collection, filter_expr):
    """
    Delete entities matching a filter expression.
    
    Args:
        collection: Collection object
        filter_expr: Filter expression (e.g., "score < 30")
    """
    try:
        print(f"\nDeleting entities with filter: {filter_expr}")
        
        # Get count before deletion
        count_before = collection.num_entities
        
        # Query to see what will be deleted
        to_delete = collection.query(
            expr=filter_expr,
            output_fields=["id"],
            limit=1000
        )
        
        print(f"  Found {len(to_delete)} entities matching filter")
        
        if len(to_delete) == 0:
            print("  No entities to delete")
            return 0
        
        # Delete entities
        collection.delete(filter_expr)
        collection.flush()
        
        # Get count after deletion
        count_after = collection.num_entities
        deleted_count = count_before - count_after
        
        print(f"✓ Deletion completed")
        print(f"  - Entities before: {count_before}")
        print(f"  - Entities after: {count_after}")
        print(f"  - Deleted: {deleted_count}")
        
        return deleted_count
    except Exception as e:
        print(f"✗ Deletion failed: {str(e)}")
        return 0


def delete_by_category(collection, category):
    """
    Delete all entities of a specific category.
    
    Args:
        collection: Collection object
        category: Category name
    """
    try:
        print(f"\nDeleting all entities in category: {category}")
        
        filter_expr = f'category == "{category}"'
        return delete_by_filter(collection, filter_expr)
    except Exception as e:
        print(f"✗ Deletion failed: {str(e)}")
        return 0


def verify_deletion(collection, ids):
    """
    Verify that entities have been deleted.
    
    Args:
        collection: Collection object
        ids: List of IDs to check
    """
    try:
        print(f"\nVerifying deletion of IDs: {ids}")
        
        # Try to query the deleted IDs
        results = collection.query(
            expr=f"id in {ids}",
            output_fields=["id"]
        )
        
        if len(results) == 0:
            print(f"✓ All entities successfully deleted")
            return True
        else:
            print(f"⚠ Found {len(results)} entities that should have been deleted:")
            for entity in results:
                print(f"  - ID: {entity['id']}")
            return False
    except Exception as e:
        print(f"✗ Verification failed: {str(e)}")
        return False


def show_collection_stats(collection):
    """Display current collection statistics."""
    try:
        print(f"\nCollection Statistics:")
        print(f"  - Name: {collection.name}")
        print(f"  - Total entities: {collection.num_entities}")
        
        # Get sample of categories
        sample = collection.query(
            expr="id >= 0",
            output_fields=["category"],
            limit=100
        )
        
        if sample:
            categories = {}
            for entity in sample:
                cat = entity['category']
                categories[cat] = categories.get(cat, 0) + 1
            
            print(f"  - Categories (sample):")
            for cat, count in categories.items():
                print(f"      • {cat}: {count}")
        
        return True
    except Exception as e:
        print(f"✗ Failed to get stats: {str(e)}")
        return False


def main():
    """Main function to demonstrate data deletion."""
    print("="*60)
    print("Milvus Delete Data Example")
    print("="*60)
    
    # Connect to Milvus
    if not connect():
        sys.exit(1)
    
    # Check if collection exists
    collection_name = "insert_demo"
    if not utility.has_collection(collection_name):
        print(f"\n✗ Collection '{collection_name}' not found!")
        print("Please run '03_insert_data.py' first to create sample data.")
        sys.exit(1)
    
    # Get collection
    collection = Collection(collection_name)
    
    # Show initial stats
    print("\n--- Initial Collection Stats ---")
    show_collection_stats(collection)
    
    # Example 1: Delete by specific IDs
    print("\n--- Example 1: Delete by IDs ---")
    ids_to_delete = [0, 1, 2, 3, 4]
    delete_by_ids(collection, ids_to_delete)
    verify_deletion(collection, ids_to_delete)
    
    # Example 2: Delete by filter (low scores)
    print("\n--- Example 2: Delete by Filter (score < 20) ---")
    delete_by_filter(collection, "score < 20")
    
    # Example 3: Delete by category
    print("\n--- Example 3: Delete by Category ---")
    delete_by_category(collection, "toys")
    
    # Show final stats
    print("\n--- Final Collection Stats ---")
    show_collection_stats(collection)
    
    print("\n" + "="*60)
    print("Delete data example completed!")
    print("="*60)
    print("\nNote: Some entities have been deleted from 'insert_demo' collection.")
    print("Run '03_insert_data.py' again to reset the data.")


if __name__ == "__main__":
    main()

