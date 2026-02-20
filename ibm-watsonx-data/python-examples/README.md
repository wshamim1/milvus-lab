# IBM watsonx.data Milvus Python Examples

This directory contains examples for working with IBM watsonx.data Milvus service, including Watson AI embeddings integration.

## Prerequisites

### 1. Install Dependencies

```bash
pip install pymilvus ibm-watsonx-ai python-dotenv
```

### 2. watsonx.data Milvus Credentials

Set these environment variables to connect to your watsonx.data Milvus instance:

```bash
export WATSONX_MILVUS_HOST='your-host.cloud.ibm.com'
export WATSONX_MILVUS_PORT='30884'
export WATSONX_MILVUS_USER='your-username'
export WATSONX_MILVUS_PASSWORD='your-password'
export WATSONX_MILVUS_SECURE='true'
export WATSONX_MILVUS_SERVER_PEM_PATH='/path/to/cert.pem'  # Optional
export WATSONX_MILVUS_SERVER_NAME='your-server-name'  # Optional
```

### 3. Watson AI Credentials (for embeddings example)

```bash
export WATSONX_API_KEY='your-watson-api-key'
export WATSONX_PROJECT_ID='your-project-id'
export WATSONX_URL='https://us-south.ml.cloud.ibm.com'  # Optional
```

## Examples

### 1. watsonx.data Connection (`01_watsonx_connection.py`)

**Purpose:** Connect to IBM watsonx.data Milvus service with SSL/TLS support.

**Features:**
- Secure connection to watsonx.data Milvus
- SSL/TLS certificate support
- Authentication with username/password
- Server information retrieval

**Run:**
```bash
python3 01_watsonx_connection.py
```

---

### 2. Watson AI Embeddings (`02_watsonx_embeddings.py`)

**Purpose:** Generate embeddings using IBM Watson AI and store them in watsonx.data Milvus.

**Features:**
- Watson AI embeddings generation (ibm/slate-125m-english-rtrvr model)
- Store text with embeddings in watsonx.data
- Semantic similarity search
- End-to-end Watson AI + watsonx.data integration

**Run:**
```bash
python3 02_watsonx_embeddings.py
```

---

## Configuration Options

### Using Environment Variables

Create a `.env` file in this directory:

```bash
# watsonx.data Milvus Configuration
WATSONX_MILVUS_HOST=your-host.cloud.ibm.com
WATSONX_MILVUS_PORT=30884
WATSONX_MILVUS_USER=your-username
WATSONX_MILVUS_PASSWORD=your-password
WATSONX_MILVUS_SECURE=true
WATSONX_MILVUS_SERVER_PEM_PATH=/path/to/cert.pem
WATSONX_MILVUS_SERVER_NAME=your-server-name

# Watson AI Configuration
WATSONX_API_KEY=your-watson-api-key
WATSONX_PROJECT_ID=your-project-id
WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

Then load it in your scripts:

```python
from dotenv import load_dotenv
load_dotenv()
```

### Getting watsonx.data Credentials

1. Log in to [IBM Cloud](https://cloud.ibm.com)
2. Navigate to your watsonx.data instance
3. Go to **Integrations** → **Milvus**
4. Copy the connection details:
   - Host
   - Port
   - Username
   - Password
5. Download SSL certificate if required

### Getting Watson AI Credentials

1. Log in to [IBM Cloud](https://cloud.ibm.com)
2. Navigate to your Watson Studio or watsonx.ai project
3. Go to **Manage** → **Access (IAM)** → **API keys**
4. Create a new API key
5. Copy your Project ID from the project settings

## Troubleshooting

### Connection Issues

**Problem:** SSL/TLS connection fails

```bash
# Verify certificate path
ls -la /path/to/cert.pem

# Check certificate validity
openssl x509 -in /path/to/cert.pem -text -noout
```

**Problem:** Authentication fails

```bash
# Verify credentials
echo $WATSONX_MILVUS_USER
echo $WATSONX_MILVUS_PASSWORD

# Test connection with curl (if HTTP API is available)
curl -u $WATSONX_MILVUS_USER:$WATSONX_MILVUS_PASSWORD \
  https://$WATSONX_MILVUS_HOST:$WATSONX_MILVUS_PORT/health
```

**Problem:** Network connectivity issues

```bash
# Test network connectivity
ping $WATSONX_MILVUS_HOST

# Test port connectivity
nc -zv $WATSONX_MILVUS_HOST $WATSONX_MILVUS_PORT
```

### Watson AI Issues

**Problem:** API key invalid

- Verify API key is correct
- Check API key has not expired
- Ensure API key has proper permissions

**Problem:** Project ID not found

- Verify project ID is correct
- Ensure you have access to the project
- Check project is in the correct region

**Problem:** Model not available

- Verify model ID: `ibm/slate-125m-english-rtrvr`
- Check your Watson AI plan includes embedding models
- Try alternative models if needed

## Differences from Local Milvus

### Connection

**Local Milvus:**
```python
connections.connect(host='localhost', port='19530')
```

**watsonx.data Milvus:**
```python
connections.connect(
    host='your-host.cloud.ibm.com',
    port=30884,
    user='username',
    password='password',
    secure=True,
    server_pem_path='/path/to/cert.pem'
)
```

### Security

- watsonx.data requires SSL/TLS
- Authentication is mandatory
- Certificate verification recommended

### Performance

- Network latency may be higher
- Consider batch operations for better performance
- Use connection pooling for production

## Best Practices

1. **Security**
   - Never commit credentials to version control
   - Use environment variables or secret managers
   - Rotate API keys regularly
   - Use SSL/TLS certificates

2. **Performance**
   - Batch insert operations when possible
   - Create appropriate indexes
   - Use connection pooling
   - Monitor query performance

3. **Error Handling**
   - Implement retry logic for network issues
   - Handle authentication failures gracefully
   - Log errors for debugging
   - Use timeouts appropriately

4. **Cost Optimization**
   - Close connections when done
   - Use efficient queries
   - Monitor resource usage
   - Consider data retention policies

## Additional Resources

- [IBM watsonx.data Documentation](https://www.ibm.com/docs/en/watsonx/watsonxdata)
- [IBM Watson AI Documentation](https://www.ibm.com/docs/en/watsonx-as-a-service)
- [Milvus Documentation](https://milvus.io/docs)
- [PyMilvus API Reference](https://milvus.io/api-reference/pymilvus/v2.3.x/About.md)

## Support

For issues related to:
- **watsonx.data**: Contact IBM Cloud Support
- **Watson AI**: Contact IBM Watson Support
- **Milvus**: Check [Milvus Community](https://discuss.milvus.io/)
- **These examples**: Open an issue in this repository