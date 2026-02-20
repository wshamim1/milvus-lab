# Milvus Quick Start Guide

Get Milvus up and running in minutes!

## 🚀 Installation (Choose One Method)

### Method 1: Docker (Recommended)

```bash
# Navigate to the directory
cd local-install

# Run the installation script
./install-milvus.sh --mode docker

# Wait for containers to start (about 30 seconds)
```

That's it! Milvus is now running on `localhost:19530`

### Method 2: Podman (Docker Alternative)

```bash
# Navigate to the directory
cd local-install

# Run the installation script
./install-milvus.sh --mode podman

# Wait for containers to start (about 30 seconds)
```

Perfect for rootless containers! Milvus is now running on `localhost:19530`

## ✅ Verify Installation

### Option 1: Using Python Test Script

```bash
# Install PyMilvus (if not already installed)
pip install pymilvus

# Run the test script
python3 test-connection.py
```

### Option 2: Using curl

```bash
# Check if Milvus is responding
curl http://localhost:9091/healthz
```

Expected output: `OK`

## 📝 Basic Usage Example

### Python Example

```python
from pymilvus import connections, Collection, CollectionSchema, FieldSchema, DataType

# 1. Connect to Milvus
connections.connect(host='localhost', port='19530')

# 2. Create a collection
fields = [
    FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
    FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=128)
]
schema = CollectionSchema(fields=fields, description="My first collection")
collection = Collection(name="my_collection", schema=schema)

# 3. Insert vectors
import random
vectors = [[random.random() for _ in range(128)] for _ in range(100)]
collection.insert([vectors])

# 4. Create index and load
index_params = {
    "metric_type": "L2",
    "index_type": "IVF_FLAT",
    "params": {"nlist": 128}
}
collection.create_index(field_name="embedding", index_params=index_params)
collection.load()

# 5. Search
search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
query_vector = [[random.random() for _ in range(128)]]
results = collection.search(
    data=query_vector,
    anns_field="embedding",
    param=search_params,
    limit=5
)

print(f"Found {len(results[0])} similar vectors")
```

## 🛠️ Common Commands

### Docker Installation

```bash
# Check status
cd ~/milvus/docker && docker-compose ps

# View logs
docker-compose logs -f

# Stop Milvus
docker-compose down

# Start Milvus
docker-compose up -d

# Restart Milvus
docker-compose restart
```

### Podman Installation

```bash
# Check status
cd ~/milvus/podman && podman-compose ps

# View logs
podman-compose logs -f

# Stop Milvus
podman-compose down

# Start Milvus
podman-compose up -d

# Restart Milvus
podman-compose restart
```


## 🔧 Troubleshooting

### Issue: "Connection refused"

**Docker:**
```bash
# Check if containers are running
docker ps | grep milvus

# If not running, start them
cd ~/milvus/docker && docker-compose up -d
```

**Standalone:**
```bash
# Start services
bash ~/milvus/scripts/start-all.sh

# Wait 10 seconds for services to initialize
sleep 10
```

### Issue: "Port already in use"

```bash
# Find what's using port 19530
lsof -i :19530

# Kill the process or change Milvus port
```

### Issue: PyMilvus not found

```bash
# Install PyMilvus
pip install pymilvus

# Or with specific version
pip install pymilvus==2.3.3
```

## 📊 Access Web Interfaces

### MinIO Console (Object Storage)
- **URL**: http://localhost:9001
- **Username**: minioadmin
- **Password**: minioadmin

### Attu (Milvus Admin UI - Optional)

Install Attu for a web-based GUI:

```bash
docker run -d --name attu -p 8000:3000 \
  -e MILVUS_URL=host.docker.internal:19530 \
  zilliz/attu:latest
```

Then visit: http://localhost:8000

## 🎯 Next Steps

1. **Read the full README**: `cat README.md`
2. **Try the examples**: Check out [PyMilvus examples](https://github.com/milvus-io/pymilvus/tree/master/examples)
3. **Learn more**: Visit [Milvus Documentation](https://milvus.io/docs)
4. **Join the community**: [Milvus Discord](https://discord.gg/8uyFbECzPX)

## 📦 Uninstall

### Docker
```bash
cd ~/milvus/docker
docker-compose down -v
rm -rf ~/milvus/docker
```

### Standalone
```bash
bash ~/milvus/scripts/stop-all.sh
rm -rf ~/milvus
```

## 💡 Tips

- **Performance**: Milvus works best with SSD storage
- **Memory**: Allocate at least 8GB RAM for optimal performance
- **Production**: Use Docker Compose or Kubernetes for production deployments
- **Backup**: Regularly backup your MinIO data directory

## 🆘 Need Help?

- Check the detailed [README.md](README.md)
- Visit [Milvus Documentation](https://milvus.io/docs)
- Ask on [Milvus Forum](https://discuss.milvus.io/)
- Join [Discord Community](https://discord.gg/8uyFbECzPX)

---

**Happy Vector Searching! 🎉**