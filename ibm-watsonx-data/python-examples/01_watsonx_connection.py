#!/usr/bin/env python3
"""
IBM watsonx.data Milvus Connection Example
Demonstrates how to connect to watsonx.data Milvus service with SSL/TLS support.
"""

from pymilvus import connections, utility
import os
import sys


def connect_to_watsonx_milvus(
    host=None,
    port=None,
    user=None,
    password=None,
    secure=True,
    server_pem_path=None,
    server_name=None,
    alias='default'
):
    """
    Connect to IBM watsonx.data Milvus service.
    
    Args:
        host: watsonx.data Milvus host
        port: watsonx.data Milvus port
        user: Username for authentication
        password: Password for authentication
        secure: Enable SSL/TLS
        server_pem_path: Path to SSL certificate (optional)
        server_name: Server name for SSL verification (optional)
        alias: Connection alias name
    
    Returns:
        bool: True if connection successful
    """
    # Get credentials from environment variables if not provided
    host = host or os.getenv('WATSONX_MILVUS_HOST', 'localhost')
    port = port or int(os.getenv('WATSONX_MILVUS_PORT', '19530'))
    user = user or os.getenv('WATSONX_MILVUS_USER', '')
    password = password or os.getenv('WATSONX_MILVUS_PASSWORD', '')
    secure_env = os.getenv('WATSONX_MILVUS_SECURE', 'true').lower() == 'true'
    secure = secure if secure is not None else secure_env
    server_pem_path = server_pem_path or os.getenv('WATSONX_MILVUS_SERVER_PEM_PATH', '')
    server_name = server_name or os.getenv('WATSONX_MILVUS_SERVER_NAME', '')
    
    try:
        print(f"Connecting to watsonx.data Milvus...")
        print(f"  Host: {host}")
        print(f"  Port: {port}")
        print(f"  User: {user if user else '(no auth)'}")
        print(f"  SSL/TLS: {'Enabled' if secure else 'Disabled'}")
        
        # Prepare connection parameters
        conn_params = {
            "alias": alias,
            "host": host,
            "port": port
        }
        
        # Add authentication if provided
        if user and password:
            conn_params["user"] = user
            conn_params["password"] = password
        
        # Add SSL/TLS configuration
        if secure:
            conn_params["secure"] = True
            if server_pem_path:
                conn_params["server_pem_path"] = server_pem_path
                print(f"  Certificate: {server_pem_path}")
            if server_name:
                conn_params["server_name"] = server_name
                print(f"  Server Name: {server_name}")
        
        # Connect to Milvus
        connections.connect(**conn_params)
        print("✓ Successfully connected to watsonx.data Milvus")
        return True
        
    except Exception as e:
        print(f"✗ Connection failed: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Verify watsonx.data Milvus endpoint is correct")
        print("2. Check credentials are valid")
        print("3. Ensure network connectivity to IBM Cloud")
        print("4. Verify firewall/security group settings")
        print("5. If using SSL, check certificate path and server name")
        return False


def get_server_info():
    """Get and display watsonx.data Milvus server information."""
    try:
        # Get server version
        version = utility.get_server_version()
        print(f"\nwatsonx.data Milvus Server Information:")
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
    """Disconnect from watsonx.data Milvus server."""
    try:
        connections.disconnect(alias)
        print("\n✓ Disconnected from watsonx.data Milvus")
        return True
    except Exception as e:
        print(f"✗ Disconnect failed: {str(e)}")
        return False


def main():
    """Main function to demonstrate watsonx.data connection."""
    print("="*60)
    print("IBM watsonx.data Milvus Connection Example")
    print("="*60)
    
    # Check if credentials are set
    if not os.getenv('WATSONX_MILVUS_HOST'):
        print("\n⚠️  watsonx.data credentials not found in environment variables")
        print("\nTo connect to watsonx.data Milvus, set these environment variables:")
        print("  export WATSONX_MILVUS_HOST='your-host.cloud.ibm.com'")
        print("  export WATSONX_MILVUS_PORT='30884'")
        print("  export WATSONX_MILVUS_USER='your-username'")
        print("  export WATSONX_MILVUS_PASSWORD='your-password'")
        print("  export WATSONX_MILVUS_SECURE='true'")
        print("  export WATSONX_MILVUS_SERVER_PEM_PATH='/path/to/cert.pem'  # Optional")
        print("  export WATSONX_MILVUS_SERVER_NAME='your-server-name'  # Optional")
        print("\nFalling back to local Milvus connection...\n")
    
    # Connect to watsonx.data Milvus
    if not connect_to_watsonx_milvus():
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

