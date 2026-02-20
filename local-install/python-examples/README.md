# Milvus Python Examples

This directory contains practical examples demonstrating various Milvus operations using PyMilvus.

## Prerequisites

Install the required dependencies:

```bash
cd local-install
pip install -r requirements.txt
```

For the Groq embeddings example (06), you'll also need a Groq API key:

```bash
# Get your API key from: https://console.groq.com/keys
export GROQ_API_KEY='your-api-key-here'
```

Make sure Milvus is running:

```bash
# Check if Milvus is running
docker ps | grep milvus
# or
podman ps | grep milvus
```

## Examples Overview

### 1. Connection (`01_connection.py`)
**Purpose:** Learn how to connect to Milvus and check server status.

**What you'll learn:**
- Connecting to Milvus server
- Getting server version and information
- Listing existing collections
- Disconnecting properly

**Run:**
```bash
python3 01_connection.py
```

---

### 2. Collection Manager (`02_collection_manager.py`)
**Purpose:** Manage collections (create, list, inspect, drop).

**What you'll learn:**
- Creating collections with custom schemas
- Defining fields (primary key, vector, scalar)
- Listing all collections
- Getting collection statistics
- Dropping collections

**Run:**
```bash
python3 02_collection_manager.py
```

---

### 3. Insert Data (`03_insert_data.py`)
**Purpose:** Insert vectors and metadata into collections.

**What you'll learn:**
- Generating sample data
- Inserting data in single batch
- Inserting data in multiple batches
- Flushing data to ensure persistence
- Verifying insertions

**Run:**
```bash
python3 03_insert_data.py
```

**Note:** This creates a collection called `insert_demo` with sample data used by subsequent examples.

---

### 4. Search and Query (`04_search_query.py`)
**Purpose:** Perform vector similarity search and scalar queries.

**What you'll learn:**
- Creating indexes for faster search
- Loading collections into memory
- Performing vector similarity search
- Filtering search results with scalar conditions
- Querying by IDs
- Querying with scalar filters

**Run:**
```bash
python3 04_search_query.py
```

**Prerequisites:** Run `03_insert_data.py` first to create sample data.

---

### 5. Delete Data (`05_delete_data.py`)
**Purpose:** Delete entities from collections.

**What you'll learn:**
- Deleting entities by IDs
- Deleting entities by filter expressions
- Deleting by category or other fields
- Verifying deletions
- Checking collection statistics

**Run:**
```bash
python3 05_delete_data.py
```

**Prerequisites:** Run `03_insert_data.py` first to create sample data.

---

### 6. Groq Embeddings (`06_groq_embeddings.py`)
**Purpose:** Generate embeddings using Groq API and perform semantic search.

**What you'll learn:**
- Using Groq API for text processing
- Generating embeddings (with fallback to sentence-transformers)
- Storing text with embeddings in Milvus
- Performing semantic similarity search
- Building a simple semantic search system

**Setup:**
```bash
# Get your Groq API key from: https://console.groq.com/keys
export GROQ_API_KEY='your-api-key-here'

# Install additional dependencies
pip install groq sentence-transformers torch
```

**Run:**
```bash
python3 06_groq_embeddings.py
```

**Note:** This example includes a fallback to sentence-transformers if Groq API key is not available. The sentence-transformers approach is actually recommended for production use as it provides dedicated embedding models.

---

## Running Examples in Order

For the best learning experience, run the examples in sequence:

```bash
# 1. Test connection
python3 01_connection.py

# 2. Learn about collections
python3 02_collection_manager.py

# 3. Insert sample data
python3 03_insert_data.py

# 4. Search and query the data
python3 04_search_query.py

# 5. Delete some data
python3 05_delete_data.py

# 6. Use Groq for embeddings (optional - requires API key)
export GROQ_API_KEY='your-key-here'
python3 06_groq_embeddings.py
```

## Common Operations

### Check Milvus Status
```python
from pymilvus import connections, utility

connections.connect(host='localhost', port='19530')
print(f"Milvus version: {utility.get_server_version()}")
print(f"Collections: {utility.list_collections()}")
```

### Create a Simple Collection
```python
from pymilvus import Collection, CollectionSchema, FieldSchema, DataType

fields = [
    FieldSchema(name="id", dtype=DataType.INT64, is_primary=True),
    FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=128)
]
schema = CollectionSchema(fields=fields)
collection = Collection(name="my_collection", schema=schema)
```

### Insert Data
```python
import random

ids = [0, 1, 2, 3, 4]
embeddings = [[random.random() for _ in range(128)] for _ in range(5)]
collection.insert([ids, embeddings])
collection.flush()
```

### Search
```python
# Create index
collection.create_index(
    field_name="embedding",
    index_params={"metric_type": "L2", "index_type": "IVF_FLAT", "params": {"nlist": 128}}
)

# Load collection
collection.load()

# Search
query_vector = [[random.random() for _ in range(128)]]
results = collection.search(
    data=query_vector,
    anns_field="embedding",
    param={"metric_type": "L2", "params": {"nprobe": 10}},
    limit=5
)
```

## Troubleshooting

### Connection Refused
```bash
# Make sure Milvus is running
docker ps | grep milvus

# If not running, start it
cd ~/milvus/docker && docker-compose up -d
# or
cd ~/milvus/podman && podman-compose up -d
```

### Collection Not Found
```bash
# Run the insert data example first
python3 03_insert_data.py
```

### Import Error
```bash
# Install PyMilvus
pip install pymilvus
```

## Additional Resources

- [Milvus Documentation](https://milvus.io/docs)
- [PyMilvus API Reference](https://milvus.io/api-reference/pymilvus/v2.3.x/About.md)
- [Milvus GitHub](https://github.com/milvus-io/milvus)
- [PyMilvus Examples](https://github.com/milvus-io/pymilvus/tree/master/examples)

## Next Steps

After completing these examples, you can:

1. **Experiment with different index types** (IVF_FLAT, IVF_SQ8, HNSW, etc.)
2. **Try different distance metrics** (L2, IP, COSINE)
3. **Work with larger datasets**
4. **Implement hybrid search** (vector + scalar filtering)
5. **Build a real application** (semantic search, recommendation system, etc.)

## Clean Up

To remove the demo collection:

```python
from pymilvus import connections, utility

connections.connect(host='localhost', port='19530')
utility.drop_collection("insert_demo")
```

Or run:
```bash
python3 -c "from pymilvus import connections, utility; connections.connect(); utility.drop_collection('insert_demo'); print('Collection dropped')"