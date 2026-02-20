# Milvus Local Installation Guide

This directory contains a comprehensive shell script to install Milvus locally with support for Docker and Podman.

## Prerequisites

### For Docker Installation (Recommended)
- **Linux**: Script will auto-install Docker if not present
- **macOS**: Install [Docker Desktop](https://www.docker.com/products/docker-desktop) manually
- **Windows**: Use WSL2 with Docker Desktop

### For Podman Installation (Docker Alternative)
- **Linux**: Script will auto-install Podman if not present
- **macOS**: Requires Homebrew, script will install Podman
- **Windows**: Use WSL2 with Podman

### System Requirements
- Minimum 8GB RAM
- 50GB free disk space
- Modern CPU with virtualization support

## Quick Start

### Docker Installation (Recommended)

```bash
# Make the script executable
chmod +x install-milvus.sh

# Install Milvus with Docker
./install-milvus.sh --mode docker
```

### Podman Installation (Docker Alternative)

```bash
# Install Milvus with Podman
./install-milvus.sh --mode podman
```

## Usage

```bash
./install-milvus.sh [OPTIONS]
```

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `-m, --mode MODE` | Installation mode: `docker` or `podman` | `docker` |
| `-v, --version VERSION` | Milvus version to install | `2.3.3` |
| `-d, --dir DIRECTORY` | Installation directory | `$HOME/milvus` |
| `-h, --help` | Display help message | - |

### Examples

```bash
# Install with Docker (default)
./install-milvus.sh

# Install with Podman
./install-milvus.sh --mode podman

# Install specific version
./install-milvus.sh --mode docker --version 2.3.2

# Install to custom directory
./install-milvus.sh --mode docker --dir /opt/milvus
```

## Container Installation Details

### Docker Installation

### What Gets Installed
- Milvus standalone container
- etcd (metadata storage)
- MinIO (object storage)

### Default Ports
- **Milvus gRPC**: `19530`
- **Milvus HTTP**: `9091`
- **etcd**: `2379`
- **MinIO**: `9000`
- **MinIO Console**: `9001`

### Managing Docker Installation

```bash
# View running containers
docker ps

# View logs
cd ~/milvus/docker
docker-compose logs -f

# Stop Milvus
docker-compose down

# Start Milvus
docker-compose up -d

# Remove all data and containers
docker-compose down -v
```

### Podman Installation

#### What Gets Installed
- Podman container runtime
- Podman Compose (via pip)
- Milvus standalone container
- etcd (metadata storage)
- MinIO (object storage)

#### Default Ports
Same as Docker installation:
- **Milvus gRPC**: `19530`
- **Milvus HTTP**: `9091`
- **etcd**: `2379`
- **MinIO**: `9000`
- **MinIO Console**: `9001`

### Managing Podman Installation

```bash
# View running containers
podman ps

# View logs
cd ~/milvus/podman
podman-compose logs -f

# Stop Milvus
podman-compose down

# Start Milvus
podman-compose up -d

# Remove all data and containers
podman-compose down -v

# On macOS, manage Podman machine
podman machine stop
podman machine start
```

## Verifying Installation

### Using Python

```python
from pymilvus import connections, utility

# Connect to Milvus
connections.connect(host='localhost', port='19530')

# Check if connection is successful
print(f"Milvus version: {utility.get_server_version()}")

# List collections
print(f"Collections: {utility.list_collections()}")
```

### Using curl

```bash
# Check Milvus health
curl http://localhost:9091/healthz

# Get Milvus version
curl http://localhost:9091/api/v1/health
```

## Troubleshooting

### Container Installation Issues

**Problem**: Docker/Podman daemon not running
```bash
# Docker on Linux
sudo systemctl start docker
sudo systemctl enable docker

# Podman on Linux
sudo systemctl start podman
sudo systemctl enable podman

# Docker on macOS
# Start Docker Desktop application

# Podman on macOS
podman machine start
```

**Problem**: Permission denied (Docker)
```bash
# Add user to docker group (Linux)
sudo usermod -aG docker $USER
# Log out and log back in
```

**Problem**: Podman Compose not found
```bash
# Install via pip
pip3 install podman-compose

# Or use system package manager
sudo apt-get install podman-compose  # Ubuntu/Debian
sudo dnf install podman-compose      # Fedora
```

**Problem**: Port already in use
```bash
# Find process using port 19530
lsof -i :19530
# Kill the process or change Milvus port in docker-compose.yml
```

### Standalone Installation Issues

**Problem**: Services won't start
```bash
# Check if ports are available
netstat -tuln | grep -E '2379|9000|19530'

# Check logs for errors
tail -f ~/milvus/*/*.log
```

**Problem**: etcd connection failed
```bash
# Verify etcd is running
ps aux | grep etcd

# Test etcd connection
curl http://localhost:2379/version
```

**Problem**: MinIO connection failed
```bash
# Verify MinIO is running
ps aux | grep minio

# Test MinIO connection
curl http://localhost:9000/minio/health/live
```

## Uninstallation

### Docker Installation

```bash
cd ~/milvus/docker
docker-compose down -v
rm -rf ~/milvus/docker
```

### Podman Installation

```bash
cd ~/milvus/podman
podman-compose down -v
rm -rf ~/milvus/podman

# Optional: Stop Podman machine on macOS
podman machine stop
```


## Performance Tuning

### Docker Installation

Edit `~/milvus/docker/docker-compose.yml` to adjust resource limits:

```yaml
services:
  standalone:
    environment:
      - MILVUS_CACHE_SIZE=4GB  # Adjust cache size
```

### Standalone Installation

Create/edit configuration file at `~/milvus/milvus-standalone/configs/milvus.yaml`:

```yaml
cache:
  cacheSize: 4GB  # Adjust based on available RAM

dataNode:
  dataNode:
    flowGraph:
      maxQueueLength: 1024  # Adjust for throughput
```

## Additional Resources

- [Milvus Documentation](https://milvus.io/docs)
- [Milvus GitHub](https://github.com/milvus-io/milvus)
- [Milvus Community](https://milvus.io/community)
- [Python SDK (PyMilvus)](https://github.com/milvus-io/pymilvus)

## System Requirements

### Minimum Requirements
- **CPU**: 4 cores
- **RAM**: 8 GB
- **Disk**: 50 GB SSD

### Recommended Requirements
- **CPU**: 8+ cores
- **RAM**: 16+ GB
- **Disk**: 100+ GB NVMe SSD

## Security Considerations

### Docker Installation
- Change default MinIO credentials in `docker-compose.yml`
- Use firewall rules to restrict access to ports
- Enable TLS for production use

### Standalone Installation
- Change MinIO credentials after installation
- Run services as non-root user
- Configure authentication for production use

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Milvus logs
3. Visit [Milvus Community Forum](https://discuss.milvus.io/)
4. Open an issue on [GitHub](https://github.com/milvus-io/milvus/issues)