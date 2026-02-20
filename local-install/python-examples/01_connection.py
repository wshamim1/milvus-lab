#!/usr/bin/env python3
"""
Milvus Connection Example
Demonstrates how to connect to Milvus and check server status.
"""

from pymilvus import connections, utility
import sys


def connect_to_milvus(host='localhost', port='19530', alias='default'):
    """
    Connect to Milvus server.
    
    Args:
        host: Milvus server host
        port: Milvus server port
        alias: Connection alias name
    
    Returns:
        bool: True if connection successful
    """
    try:
        print(f"Connecting to Milvus at {host}:{port}...")
        connections.connect(
            alias=alias,
            host=host,
            port=port
        )
        print("✓ Successfully connected to Milvus")
        return True
    except Exception as e:
        print(f"✗ Connection failed: {str(e)}")
        return False


def get_server_info():
    """Get and display Milvus server information."""
    try:
        # Get server version
        version = utility.get_server_version()
        print(f"\nMilvus Server Information:")
        print(f"  Version: {version}")
        
        # List all collections
        collections = utility.list_collections()
        print(f"  Collections: {len(collections)}")
        if collections:
            for col in collections:
                print(f"    - {col}")
        else:
            print("    (No collections yet)")
        
        return True
    except Exception as e:
        print(f"✗ Failed to get server info: {str(e)}")
        return False


def disconnect_from_milvus(alias='default'):
    """Disconnect from Milvus server."""
    try:
        connections.disconnect(alias)
        print("\n✓ Disconnected from Milvus")
        return True
    except Exception as e:
        print(f"✗ Disconnect failed: {str(e)}")
        return False


def main():
    """Main function to demonstrate connection."""
    print("="*60)
    print("Milvus Connection Example")
    print("="*60)
    
    # Connect to Milvus
    if not connect_to_milvus():
        sys.exit(1)
    
    # Get server information
    get_server_info()
    
    # Disconnect
    disconnect_from_milvus()
    
    print("\n" + "="*60)
    print("Connection example completed successfully!")
    print("="*60)


if __name__ == "__main__":
    main()


