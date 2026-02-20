# Milvus Lab - Local & IBM watsonx.data Integration

Complete setup for running Milvus vector database locally or connecting to IBM watsonx.data Milvus service with Python examples.

## 🚀 Quick Start

### Option 1: Local Milvus Installation

```bash
# Install Milvus with Docker
cd local-install
./install-milvus.sh docker

# Set up Python environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run examples
python python-examples/01_connection.py
```

### Option 2: IBM watsonx.data Milvus

```bash
# Set up Python environment
cd ibm-watsonx-data
python -m venv ../.venv
source ../.venv/bin/activate
pip install -r requirements.txt

# Configure credentials
cp .env.example .env
# Edit .env with your watsonx.data credentials

# Run examples
python python-examples/01_watsonx_connection.py
python python-examples/02_watsonx_embeddings.py
```

## 📁 Project Structure

```
milvus-lab/
├── local-install/              # Local Milvus installation
│   ├── install-milvus.sh      # Installation script (Docker/Podman)
│   ├── start-all-services.sh  # Start services
│   ├── stop-all-services.sh   # Stop services
│   ├── requirements.txt       # Python dependencies
│   └── python-examples/       # Local Milvus examples
│       ├── 01_connection.py
│       ├── 02_collection_manager.py
│       ├── 03_insert_data.py
│       ├── 04_search_query.py
│       ├── 05_delete_data.py
│       └── 06_groq_embeddings.py
│
└── ibm-watsonx-data/          # IBM watsonx.data integration
    ├── .env.example           # Environment template
    ├── requirements.txt       # Python dependencies
    ├── certs/                 # SSL certificates
    └── python-examples/       # watsonx.data examples
        ├── 01_watsonx_connection.py
        ├── 02_watsonx_embeddings.py
        ├── 03_collection_manager.py
        ├── 04_insert_search.py
        ├── 05_delete_data.py
        ├── list_watson_models.py
        └── watsonx_helper.py
```

## 🔧 Local Installation

### Prerequisites

- **Docker** or **Podman** (for containerized installation)
- **Python 3.8+**
- **macOS, Linux, or Windows with WSL**

### Installation Modes

#### Docker Mode (Recommended)
```bash
cd local-install
./install-milvus.sh docker
```

#### Podman Mode
```bash
cd local-install
./install-milvus.sh podman
```

### Managing Services

```bash
# Start all services
./start-all-services.sh

# Stop all services
./stop-all-services.sh

# Validate installation
./validate-installation.sh
```

### Python Setup

```bash
cd local-install
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## ☁️ IBM watsonx.data Setup

### Prerequisites

1. **IBM Cloud Account** with watsonx.data access
2. **Milvus Service Instance** in watsonx.data
3. **Watson AI API Key** and Project ID

### Configuration

1. **Copy environment template:**
   ```bash
   cd ibm-watsonx-data
   cp .env.example .env
   ```

2. **Edit `.env` with your credentials:**
   ```bash
   # IBM watsonx.data Milvus Connection
   WATSONX_MILVUS_HOST=your-instance-id.region.lakehouse.appdomain.cloud
   WATSONX_MILVUS_PORT=30884
   WATSONX_MILVUS_USER=ibmlhapikey_your-email@example.com
   WATSONX_MILVUS_PASSWORD=your-milvus-password
   WATSONX_MILVUS_SECURE=true
   WATSONX_MILVUS_SERVER_PEM_PATH=certs/watsonx_lakehouse.pem
   
   # IBM Watson AI Configuration
   WATSONX_API_KEY=your-watson-api-key
   WATSONX_PROJECT_ID=your-project-id
   WATSONX_URL=https://us-south.ml.cloud.ibm.com
   ```

3. **Add SSL Certificate:**
   ```bash
   # Download your watsonx.data SSL certificate
   # Place it in: ibm-watsonx-data/certs/watsonx_lakehouse.pem
   ```

4. **Install Python dependencies:**
   ```bash
   cd ibm-watsonx-data
   python -m venv ../.venv
   source ../.venv/bin/activate
   pip install -r requirements.txt
   ```

## 📚 Python Examples

### Local Milvus Examples

| Example | Description |
|---------|-------------|
| `01_connection.py` | Basic connection and server info |
| `02_collection_manager.py` | Create, list, and manage collections |
| `03_insert_data.py` | Insert vectors and metadata |
| `04_search_query.py` | Vector similarity search |
| `05_delete_data.py` | Delete data and collections |
| `06_groq_embeddings.py` | Generate embeddings with Groq API |

### watsonx.data Examples

| Example | Description |
|---------|-------------|
| `01_watsonx_connection.py` | Connect to watsonx.data Milvus |
| `02_watsonx_embeddings.py` | Generate embeddings with Watson AI |
| `03_collection_manager.py` | Manage collections in watsonx.data |
| `04_insert_search.py` | Insert and search operations |
| `05_delete_data.py` | Delete operations |
| `list_watson_models.py` | List available Watson AI models |
| `watsonx_helper.py` | Reusable connection utilities |

## 🔍 Usage Examples

### Local Milvus - Basic Operations

```python
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType

# Connect
connections.connect(host="localhost", port="19530")

# Create collection
fields = [
    FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
    FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=128)
]
schema = CollectionSchema(fields=fields)
collection = Collection(name="my_collection", schema=schema)

# Insert data
import random
vectors = [[random.random() for _ in range(128)] for _ in range(100)]
collection.insert([vectors])

# Search
collection.load()
results = collection.search(
    data=[vectors[0]],
    anns_field="embedding",
    param={"metric_type": "L2", "params": {"nprobe": 10}},
    limit=5
)
```

### watsonx.data - Watson AI Embeddings

```python
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import Embeddings
from pymilvus import connections

# Connect to watsonx.data
connections.connect(
    host="your-host.lakehouse.appdomain.cloud",
    port=30884,
    user="your-user",
    password="your-password",
    secure=True,
    server_pem_path="certs/watsonx_lakehouse.pem"
)

# Initialize Watson AI embeddings
credentials = Credentials(
    url="https://us-south.ml.cloud.ibm.com",
    api_key="your-api-key"
)

embeddings = Embeddings(
    model_id="ibm/granite-embedding-278m-multilingual",
    credentials=credentials,
    project_id="your-project-id"
)

# Generate embeddings
text = "IBM Watson is an AI platform"
embedding = embeddings.embed_query(text)
print(f"Embedding dimension: {len(embedding)}")  # 768
```

## 🐛 Troubleshooting

### Common Issues

#### 1. `ModuleNotFoundError: No module named 'pkg_resources'`

**Solution:** This is fixed in the requirements.txt files. Ensure you're using:
```bash
pip install "setuptools<70.0.0" "marshmallow<4.0.0"
```

#### 2. SSL Connection Errors

**Symptoms:** `SSL_ERROR_SSL: error:100000f7:SSL routines:OPENSSL_internal:WRONG_VERSION_NUMBER`

**Solutions:**
- Verify `WATSONX_MILVUS_SECURE=true` in `.env`
- Check SSL certificate path is correct
- Ensure certificate file exists and is readable

#### 3. Watson AI Model Not Found (404)

**Solution:** Use the correct model ID:
```python
# ✅ Correct
model_id="ibm/granite-embedding-278m-multilingual"

# ❌ Incorrect (deprecated)
model_id="ibm/slate-125m-english-rtrvr"
```

List available models:
```bash
python python-examples/list_watson_models.py
```

#### 4. Dimension Mismatch Error

**Symptoms:** `Collection field dim is 384, but entities field dim is 768`

**Solution:** IBM Granite model produces 768-dimensional vectors:
```python
# Create collection with correct dimension
collection = create_collection(dim=768)
```

## 📦 Dependencies

### Core Dependencies
- `pymilvus==2.3.3` - Milvus Python client
- `setuptools<70.0.0` - Required for pkg_resources
- `marshmallow<4.0.0` - Required for environs compatibility

### Optional Dependencies
- `ibm-watsonx-ai>=0.2.0` - Watson AI SDK
- `groq>=0.4.0` - Groq API client
- `sentence-transformers>=2.2.0` - Local embeddings
- `python-dotenv>=1.0.0` - Environment variables

## 🔐 Security Notes

1. **Never commit `.env` files** - They contain sensitive credentials
2. **Use `.gitignore`** - Already configured to exclude sensitive files
3. **SSL/TLS** - Always use secure connections for production
4. **API Keys** - Rotate regularly and use least-privilege access

## 📖 Additional Resources

- [Milvus Documentation](https://milvus.io/docs)
- [IBM watsonx.data Documentation](https://www.ibm.com/docs/en/watsonx/watsonxdata)
- [IBM Watson AI Documentation](https://www.ibm.com/docs/en/watsonx-as-a-service)
- [PyMilvus GitHub](https://github.com/milvus-io/pymilvus)

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📄 License

This project is provided as-is for educational and development purposes.

---

**Made with Bob** 🤖