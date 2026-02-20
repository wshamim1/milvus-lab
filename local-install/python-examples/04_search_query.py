#!/usr/bin/env python3
"""
Milvus Search and Query Example
Demonstrates vector similarity search and scalar filtering.
"""

from pymilvus import connections, Collection, utility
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


def create_index(collection, field_name="embedding"):
    """
    Create an index on the vector field for faster search.
    
    Args:
        collection: Collection object
        field_name: Name of the vector field
    """
    try:
        print(f"\nCreating index on field '{field_name}'...")
        
        # Define index parameters
        index_params = {
            "metric_type": "L2",  # L2 distance (Euclidean)
            "index_type": "IVF_FLAT",  # Index type
            "params": {"nlist": 128}  # Number of cluster units
        }
        
        # Create index
        collection.create_index(
            field_name=field_name,
            index_params=index_params
        )
        
        print(f"✓ Index created successfully")
        print(f"  - Metric type: {index_params['metric_type']}")
        print(f"  - Index type: {index_params['index_type']}")
        
        return True
    except Exception as e:
        print(f"✗ Failed to create index: {str(e)}")
        return False


def load_collection(collection):
    """Load collection into memory for search."""
    try:
        print(f"\nLoading collection '{collection.name}' into memory...")
        collection.load()
        print(f"✓ Collection loaded")
        return True
    except Exception as e:
        print(f"✗ Failed to load collection: {str(e)}")
        return False


def vector_search(collection, query_vectors, top_k=5):
    """
    Perform vector similarity search.
    
    Args:
        collection: Collection object
        query_vectors: List of query vectors
        top_k: Number of top results to return
    
    Returns:
        Search results
    """
    try:
        print(f"\nPerforming vector search...")
        print(f"  - Query vectors: {len(query_vectors)}")
        print(f"  - Top K: {top_k}")
        
        # Define search parameters
        search_params = {
            "metric_type": "L2",
            "params": {"nprobe": 10}  # Number of clusters to search
        }
        
        # Perform search
        results = collection.search(
            data=query_vectors,
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=["category", "score"]  # Return these fields
        )
        
        print(f"✓ Search completed")
        
        # Display results
        for i, hits in enumerate(results):
            print(f"\n  Query {i+1} - Top {len(hits)} results:")
            for j, hit in enumerate(hits):
                print(f"    {j+1}. ID: {hit.id}, Distance: {hit.distance:.4f}")
                print(f"       Category: {hit.entity.get('category')}, Score: {hit.entity.get('score'):.2f}")
        
        return results
    except Exception as e:
        print(f"✗ Search failed: {str(e)}")
        return None


def filtered_search(collection, query_vectors, filter_expr, top_k=5):
    """
    Perform vector search with scalar filtering.
    
    Args:
        collection: Collection object
        query_vectors: List of query vectors
        filter_expr: Filter expression (e.g., "score > 50")
        top_k: Number of top results to return
    """
    try:
        print(f"\nPerforming filtered search...")
        print(f"  - Filter: {filter_expr}")
        print(f"  - Top K: {top_k}")
        
        search_params = {
            "metric_type": "L2",
            "params": {"nprobe": 10}
        }
        
        # Perform search with filter
        results = collection.search(
            data=query_vectors,
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            expr=filter_expr,  # Apply filter
            output_fields=["category", "score"]
        )
        
        print(f"✓ Filtered search completed")
        
        # Display results
        for i, hits in enumerate(results):
            print(f"\n  Query {i+1} - Top {len(hits)} results (filtered):")
            for j, hit in enumerate(hits):
                print(f"    {j+1}. ID: {hit.id}, Distance: {hit.distance:.4f}")
                print(f"       Category: {hit.entity.get('category')}, Score: {hit.entity.get('score'):.2f}")
        
        return results
    except Exception as e:
        print(f"✗ Filtered search failed: {str(e)}")
        return None


def query_by_ids(collection, ids):
    """
    Query entities by their IDs.
    
    Args:
        collection: Collection object
        ids: List of entity IDs
    """
    try:
        print(f"\nQuerying entities by IDs: {ids}")
        
        # Query by IDs
        results = collection.query(
            expr=f"id in {ids}",
            output_fields=["id", "category", "score"]
        )
        
        print(f"✓ Query completed, found {len(results)} entities:")
        for entity in results:
            print(f"  - ID: {entity['id']}, Category: {entity['category']}, Score: {entity['score']:.2f}")
        
        return results
    except Exception as e:
        print(f"✗ Query failed: {str(e)}")
        return None


def query_with_filter(collection, filter_expr, limit=10):
    """
    Query entities with scalar filter.
    
    Args:
        collection: Collection object
        filter_expr: Filter expression
        limit: Maximum number of results
    """
    try:
        print(f"\nQuerying with filter: {filter_expr}")
        
        results = collection.query(
            expr=filter_expr,
            output_fields=["id", "category", "score"],
            limit=limit
        )
        
        print(f"✓ Query completed, found {len(results)} entities:")
        for entity in results[:5]:  # Show first 5
            print(f"  - ID: {entity['id']}, Category: {entity['category']}, Score: {entity['score']:.2f}")
        if len(results) > 5:
            print(f"  ... and {len(results) - 5} more")
        
        return results
    except Exception as e:
        print(f"✗ Query failed: {str(e)}")
        return None


def main():
    """Main function to demonstrate search and query."""
    print("="*60)
    print("Milvus Search and Query Example")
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
    print(f"\n✓ Using collection '{collection_name}' with {collection.num_entities} entities")
    
    # Create index
    print("\n--- Creating Index ---")
    create_index(collection)
    
    # Load collection
    print("\n--- Loading Collection ---")
    load_collection(collection)
    
    # Generate query vectors
    dim = 128
    query_vectors = [[random.random() for _ in range(dim)] for _ in range(2)]
    
    # Example 1: Basic vector search
    print("\n--- Example 1: Basic Vector Search ---")
    vector_search(collection, query_vectors, top_k=5)
    
    # Example 2: Filtered vector search
    print("\n--- Example 2: Filtered Vector Search ---")
    filtered_search(collection, query_vectors, filter_expr="score > 50", top_k=3)
    
    # Example 3: Query by IDs
    print("\n--- Example 3: Query by IDs ---")
    query_by_ids(collection, [0, 5, 10, 15, 20])
    
    # Example 4: Query with filter
    print("\n--- Example 4: Query with Scalar Filter ---")
    query_with_filter(collection, filter_expr='category == "electronics"', limit=5)
    
    print("\n" + "="*60)
    print("Search and query example completed!")
    print("="*60)


if __name__ == "__main__":
    main()

