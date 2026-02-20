# SSL Certificates for watsonx.data

Place your watsonx.data SSL certificate in this directory.

## Getting Your Certificate

1. Log in to [IBM Cloud](https://cloud.ibm.com)
2. Navigate to your watsonx.data instance
3. Go to **Integrations** → **Milvus**
4. Download the SSL certificate (usually named `watsonx_lakehouse.pem`)
5. Place it in this directory

## File Structure

```
certs/
├── README.md (this file)
└── watsonx_lakehouse.pem (your certificate - not tracked by git)
```

## Usage

The certificate path is configured in `.env`:

```bash
WATSONX_MILVUS_SERVER_PEM_PATH=./certs/watsonx_lakehouse.pem
```

## Security Note

⚠️ **Important**: Certificate files are automatically ignored by git (see `.gitignore`).
Never commit actual certificates to version control.