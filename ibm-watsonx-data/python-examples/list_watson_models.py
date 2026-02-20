#!/usr/bin/env python3
"""
List available Watson AI models for embeddings.
"""

import os
from dotenv import load_dotenv

load_dotenv()

try:
    from ibm_watsonx_ai import Credentials, APIClient
except ImportError:
    print("✗ ibm-watsonx-ai library not installed")
    print("  Install with: pip install ibm-watsonx-ai")
    exit(1)

def list_embedding_models():
    """List available embedding models in Watson AI."""
    try:
        api_key = os.getenv('WATSONX_API_KEY')
        project_id = os.getenv('WATSONX_PROJECT_ID')
        url = os.getenv('WATSONX_URL', 'https://us-south.ml.cloud.ibm.com')
        
        if not api_key or not project_id:
            print("✗ Watson AI credentials not found")
            print("\nSet these environment variables:")
            print("  export WATSONX_API_KEY='your-api-key'")
            print("  export WATSONX_PROJECT_ID='your-project-id'")
            return
        
        # Create credentials
        credentials = Credentials(
            url=url,
            api_key=api_key
        )
        
        # Create API client
        client = APIClient(credentials, project_id=project_id)
        
        print("="*60)
        print("Available Watson AI Embedding Models")
        print("="*60)
        
        # List foundation models
        models = client.foundation_models.get_model_specs()
        
        print("\nEmbedding Models:")
        embedding_models = []
        for model in models['resources']:
            if 'embed' in model.get('task_ids', []) or 'embedding' in model.get('model_id', '').lower():
                model_id = model.get('model_id', 'N/A')
                embedding_models.append(model_id)
                print(f"  - {model_id}")
        
        if not embedding_models:
            print("  No embedding models found in the response")
            print("\nTrying alternative approach...")
            
            # Try to get all models
            print("\nAll Available Models:")
            for model in models['resources']:
                model_id = model.get('model_id', 'N/A')
                tasks = model.get('task_ids', [])
                print(f"  - {model_id}")
                print(f"    Tasks: {', '.join(tasks)}")
        
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"✗ Failed to list models: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    list_embedding_models()

