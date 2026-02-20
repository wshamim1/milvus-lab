#!/bin/bash

# Stop All Milvus Services Script
# Stops Docker, Podman, and standalone installations

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

INSTALL_DIR="$HOME/milvus"

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

echo ""
echo "=========================================="
echo "Stopping All Milvus Services"
echo "=========================================="
echo ""

stopped_something=false

# Stop standalone installation
if [ -d "$INSTALL_DIR/milvus-standalone" ]; then
    print_info "Checking standalone installation..."
    
    if [ -f "$INSTALL_DIR/milvus-standalone/milvus.pid" ]; then
        pid=$(cat "$INSTALL_DIR/milvus-standalone/milvus.pid")
        if kill $pid 2>/dev/null; then
            print_success "Stopped Milvus (PID: $pid)"
            rm "$INSTALL_DIR/milvus-standalone/milvus.pid"
            stopped_something=true
        else
            print_warning "Milvus process (PID: $pid) not found"
            rm "$INSTALL_DIR/milvus-standalone/milvus.pid"
        fi
    elif pgrep -f "milvus run standalone" > /dev/null; then
        pkill -f "milvus run standalone"
        print_success "Stopped Milvus process"
        stopped_something=true
    fi
fi

# Stop MinIO
if [ -d "$INSTALL_DIR/minio" ]; then
    if [ -f "$INSTALL_DIR/minio/minio.pid" ]; then
        pid=$(cat "$INSTALL_DIR/minio/minio.pid")
        if kill $pid 2>/dev/null; then
            print_success "Stopped MinIO (PID: $pid)"
            rm "$INSTALL_DIR/minio/minio.pid"
            stopped_something=true
        else
            print_warning "MinIO process (PID: $pid) not found"
            rm "$INSTALL_DIR/minio/minio.pid"
        fi
    elif pgrep -f "minio server" > /dev/null; then
        pkill -f "minio server"
        print_success "Stopped MinIO process"
        stopped_something=true
    fi
fi

# Stop etcd
if [ -d "$INSTALL_DIR/etcd" ]; then
    if [ -f "$INSTALL_DIR/etcd/etcd.pid" ]; then
        pid=$(cat "$INSTALL_DIR/etcd/etcd.pid")
        if kill $pid 2>/dev/null; then
            print_success "Stopped etcd (PID: $pid)"
            rm "$INSTALL_DIR/etcd/etcd.pid"
            stopped_something=true
        else
            print_warning "etcd process (PID: $pid) not found"
            rm "$INSTALL_DIR/etcd/etcd.pid"
        fi
    elif pgrep -f "etcd --data-dir" > /dev/null; then
        pkill -f "etcd --data-dir"
        print_success "Stopped etcd process"
        stopped_something=true
    fi
fi

# Stop Docker containers
if [ -d "$INSTALL_DIR/docker" ]; then
    print_info "Checking Docker installation..."
    if command -v docker-compose > /dev/null 2>&1; then
        cd "$INSTALL_DIR/docker"
        if docker-compose ps 2>/dev/null | grep -q "Up"; then
            print_info "Stopping Docker containers..."
            docker-compose down
            print_success "Stopped Docker containers"
            stopped_something=true
        fi
    elif command -v docker > /dev/null 2>&1; then
        if docker compose ps 2>/dev/null | grep -q "Up"; then
            print_info "Stopping Docker containers..."
            cd "$INSTALL_DIR/docker"
            docker compose down
            print_success "Stopped Docker containers"
            stopped_something=true
        fi
    fi
fi

# Stop Podman containers
if [ -d "$INSTALL_DIR/podman" ]; then
    print_info "Checking Podman installation..."
    if command -v podman-compose > /dev/null 2>&1; then
        cd "$INSTALL_DIR/podman"
        if podman-compose ps 2>/dev/null | grep -q "Up"; then
            print_info "Stopping Podman containers..."
            podman-compose down
            print_success "Stopped Podman containers"
            stopped_something=true
        fi
    fi
fi

# Stop standalone Docker container
if [ -d "$INSTALL_DIR/standalone" ]; then
    print_info "Checking standalone installation..."
    if command -v docker > /dev/null 2>&1; then
        if docker ps | grep -q "milvus-standalone"; then
            print_info "Stopping Milvus standalone container..."
            cd "$INSTALL_DIR/standalone"
            bash standalone_embed.sh stop
            print_success "Stopped Milvus standalone container"
            stopped_something=true
        fi
    fi
fi

echo ""
if [ "$stopped_something" = true ]; then
    print_success "All Milvus services have been stopped"
else
    print_warning "No running Milvus services found"
fi

echo ""
echo "To verify all services are stopped, run:"
echo "  ./validate-installation.sh"
echo ""
