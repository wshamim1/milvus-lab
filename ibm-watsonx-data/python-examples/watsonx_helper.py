"""
Helper module for IBM watsonx.data Milvus connections.
Provides reusable connection functions with SSL/TLS support.
"""

from pymilvus import connections
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def get_watsonx_config():
    """
    Get watsonx.data configuration from environment variables.
    
    Returns:
        dict: Configuration dictionary
    """
    return {
        'host': os.getenv('WATSONX_MILVUS_HOST', 'localhost'),
        'port': int(os.getenv('WATSONX_MILVUS_PORT', '19530')),
        'user': os.getenv('WATSONX_MILVUS_USER', ''),
        'password': os.getenv('WATSONX_MILVUS_PASSWORD', ''),
        'secure': os.getenv('WATSONX_MILVUS_SECURE', 'false').lower() == 'true',
        'server_pem_path': os.getenv('WATSONX_MILVUS_SERVER_PEM_PATH', ''),
        'server_name': os.getenv('WATSONX_MILVUS_SERVER_NAME', '')
    }


def connect_watsonx(alias='default', verbose=True):
    """
    Connect to IBM watsonx.data Milvus service.
    
    Args:
        alias: Connection alias name
        verbose: Print connection details
    
    Returns:
        bool: True if connection successful
    """
    config = get_watsonx_config()
    
    try:
        if verbose:
            print(f"Connecting to watsonx.data Milvus...")
            print(f"  Host: {config['host']}")
            print(f"  Port: {config['port']}")
            print(f"  User: {config['user'] if config['user'] else '(no auth)'}")
            print(f"  SSL/TLS: {'Enabled' if config['secure'] else 'Disabled'}")
        
        # Prepare connection parameters
        conn_params = {
            "alias": alias,
            "host": config['host'],
            "port": config['port']
        }
        
        # Add authentication
        if config['user'] and config['password']:
            conn_params["user"] = config['user']
            conn_params["password"] = config['password']
        
        # Add SSL/TLS
        if config['secure']:
            conn_params["secure"] = True
            if config['server_pem_path']:
                conn_params["server_pem_path"] = config['server_pem_path']
                if verbose:
                    print(f"  Certificate: {config['server_pem_path']}")
            if config['server_name']:
                conn_params["server_name"] = config['server_name']
                if verbose:
                    print(f"  Server Name: {config['server_name']}")
        
        # Connect
        connections.connect(**conn_params)
        
        if verbose:
            print("✓ Successfully connected to watsonx.data Milvus")
        
        return True
        
    except Exception as e:
        if verbose:
            print(f"✗ Connection failed: {str(e)}")
        return False


def disconnect_watsonx(alias='default', verbose=True):
    """
    Disconnect from watsonx.data Milvus.
    
    Args:
        alias: Connection alias name
        verbose: Print disconnect message
    
    Returns:
        bool: True if disconnect successful
    """
    try:
        connections.disconnect(alias)
        if verbose:
            print("✓ Disconnected from watsonx.data Milvus")
        return True
    except Exception as e:
        if verbose:
            print(f"✗ Disconnect failed: {str(e)}")
        return False

