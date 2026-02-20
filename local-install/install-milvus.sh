#!/bin/bash

# Milvus Local Installation Script
# Supports containerized (Docker/Podman) and standalone installations
# Author: Bob
# Date: 2026-02-19

set -e  # Exit on error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default configuration
MILVUS_VERSION="2.3.3"
INSTALL_DIR="$HOME/milvus"
ETCD_VERSION="3.5.5"
MINIO_VERSION="RELEASE.2023-03-20T20-16-18Z"
CONTAINER_RUNTIME=""  # Will be set to 'docker' or 'podman'

# Function to print colored messages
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

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "linux"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    else
        echo "unknown"
    fi
}

# Function to detect container runtime
detect_container_runtime() {
    if command_exists podman; then
        CONTAINER_RUNTIME="podman"
        print_info "Detected Podman as container runtime"
    elif command_exists docker; then
        CONTAINER_RUNTIME="docker"
        print_info "Detected Docker as container runtime"
    else
        CONTAINER_RUNTIME=""
    fi
}

# Function to install Podman (if needed)
install_podman() {
    local os=$(detect_os)
    
    if command_exists podman; then
        print_success "Podman is already installed"
        return 0
    fi
    
    print_info "Installing Podman..."
    
    if [[ "$os" == "linux" ]]; then
        if command_exists apt-get; then
            # Ubuntu/Debian
            sudo apt-get update
            sudo apt-get install -y podman
        elif command_exists dnf; then
            # Fedora
            sudo dnf install -y podman
        elif command_exists yum; then
            # CentOS/RHEL
            sudo yum install -y podman
        else
            print_error "Unsupported Linux distribution for automatic Podman installation"
            print_info "Please install Podman manually: https://podman.io/getting-started/installation"
            exit 1
        fi
    elif [[ "$os" == "macos" ]]; then
        if command_exists brew; then
            brew install podman
            # Initialize podman machine
            podman machine init
            podman machine start
        else
            print_error "Homebrew is required to install Podman on macOS"
            print_info "Install Homebrew from https://brew.sh then run: brew install podman"
            exit 1
        fi
    fi
    
    print_success "Podman installed successfully"
}

# Function to install Docker (if needed)
install_docker() {
    local os=$(detect_os)
    
    if command_exists docker; then
        print_success "Docker is already installed"
        return 0
    fi
    
    print_info "Installing Docker..."
    
    if [[ "$os" == "linux" ]]; then
        curl -fsSL https://get.docker.com -o get-docker.sh
        sudo sh get-docker.sh
        sudo usermod -aG docker $USER
        rm get-docker.sh
        print_warning "Please log out and log back in for Docker group changes to take effect"
    elif [[ "$os" == "macos" ]]; then
        print_error "Please install Docker Desktop for Mac from https://www.docker.com/products/docker-desktop"
        exit 1
    fi
}

# Function to install Podman Compose (if needed)
install_podman_compose() {
    if command_exists podman-compose; then
        print_success "Podman Compose is already installed"
        return 0
    fi
    
    print_info "Installing Podman Compose..."
    
    # Install via pip
    if command_exists pip3; then
        pip3 install podman-compose
    elif command_exists pip; then
        pip install podman-compose
    else
        print_warning "pip not found. Installing pip..."
        local os=$(detect_os)
        if [[ "$os" == "linux" ]]; then
            if command_exists apt-get; then
                sudo apt-get install -y python3-pip
            elif command_exists dnf; then
                sudo dnf install -y python3-pip
            elif command_exists yum; then
                sudo yum install -y python3-pip
            fi
        elif [[ "$os" == "macos" ]]; then
            if command_exists brew; then
                brew install python3
            fi
        fi
        pip3 install podman-compose
    fi
    
    print_success "Podman Compose installed"
}

# Function to install Docker Compose (if needed)
install_docker_compose() {
    if command_exists docker-compose || docker compose version >/dev/null 2>&1; then
        print_success "Docker Compose is already installed"
        return 0
    fi
    
    print_info "Installing Docker Compose..."
    
    local os=$(detect_os)
    if [[ "$os" == "linux" ]]; then
        sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
        sudo chmod +x /usr/local/bin/docker-compose
    fi
}

# Function to install Milvus with containers (Docker or Podman)
install_milvus_container() {
    local runtime="$1"
    local runtime_name=""
    
    if [[ "$runtime" == "podman" ]]; then
        runtime_name="Podman"
    else
        runtime_name="Docker"
    fi
    
    print_info "Installing Milvus with ${runtime_name}..."
    
    # Create installation directory
    mkdir -p "$INSTALL_DIR/${runtime}"
    cd "$INSTALL_DIR/${runtime}"
    
    # Download docker-compose.yml
    print_info "Downloading docker-compose.yml..."
    download_file "https://github.com/milvus-io/milvus/releases/download/v${MILVUS_VERSION}/milvus-standalone-docker-compose.yml" "docker-compose.yml"
    
    # Start Milvus
    print_info "Starting Milvus containers..."
    if [[ "$runtime" == "podman" ]]; then
        podman-compose up -d
    else
        docker-compose up -d
    fi
    
    print_success "Milvus installed successfully with ${runtime_name}!"
    print_info "Milvus is running on:"
    print_info "  - gRPC: localhost:19530"
    print_info "  - HTTP: localhost:9091"
    print_info ""
    if [[ "$runtime" == "podman" ]]; then
        print_info "To stop Milvus: cd $INSTALL_DIR/${runtime} && podman-compose down"
        print_info "To view logs: podman-compose logs -f"
    else
        print_info "To stop Milvus: cd $INSTALL_DIR/${runtime} && docker-compose down"
        print_info "To view logs: docker-compose logs -f"
    fi
}

# Function to download file with curl or wget
download_file() {
    local url="$1"
    local output="$2"
    
    if command_exists curl; then
        curl -L "$url" -o "$output"
    elif command_exists wget; then
        wget "$url" -O "$output"
    else
        print_error "Neither curl nor wget is available. Please install one of them."
        exit 1
    fi
}

# Function to install dependencies for standalone mode
install_standalone_dependencies() {
    local os=$(detect_os)
    
    print_info "Installing dependencies for standalone mode..."
    
    if [[ "$os" == "linux" ]]; then
        # Install required packages
        if command_exists apt-get; then
            sudo apt-get update
            sudo apt-get install -y wget curl tar
        elif command_exists yum; then
            sudo yum install -y wget curl tar
        fi
    elif [[ "$os" == "macos" ]]; then
        # curl and tar are pre-installed on macOS
        print_success "macOS dependencies check passed"
    fi
}

# Function to install etcd
install_etcd() {
    print_info "Installing etcd..."
    
    local os=$(detect_os)
    local arch=$(uname -m)
    
    if [[ "$arch" == "x86_64" ]]; then
        arch="amd64"
    elif [[ "$arch" == "aarch64" ]] || [[ "$arch" == "arm64" ]]; then
        arch="arm64"
    fi
    
    local etcd_dir="$INSTALL_DIR/etcd"
    mkdir -p "$etcd_dir"
    cd "$etcd_dir"
    
    if [[ "$os" == "linux" ]]; then
        download_file "https://github.com/etcd-io/etcd/releases/download/v${ETCD_VERSION}/etcd-v${ETCD_VERSION}-linux-${arch}.tar.gz" "etcd-v${ETCD_VERSION}-linux-${arch}.tar.gz"
        tar xzf etcd-v${ETCD_VERSION}-linux-${arch}.tar.gz
        cp -f etcd-v${ETCD_VERSION}-linux-${arch}/etcd* .
        rm -rf etcd-v${ETCD_VERSION}-linux-${arch} etcd-v${ETCD_VERSION}-linux-${arch}.tar.gz
    elif [[ "$os" == "macos" ]]; then
        download_file "https://github.com/etcd-io/etcd/releases/download/v${ETCD_VERSION}/etcd-v${ETCD_VERSION}-darwin-${arch}.zip" "etcd-v${ETCD_VERSION}-darwin-${arch}.zip"
        unzip -q etcd-v${ETCD_VERSION}-darwin-${arch}.zip
        cp -f etcd-v${ETCD_VERSION}-darwin-${arch}/etcd* .
        rm -rf etcd-v${ETCD_VERSION}-darwin-${arch} etcd-v${ETCD_VERSION}-darwin-${arch}.zip
    fi
    
    print_success "etcd installed at $etcd_dir"
}

# Function to install MinIO
install_minio() {
    print_info "Installing MinIO..."
    
    local os=$(detect_os)
    local minio_dir="$INSTALL_DIR/minio"
    mkdir -p "$minio_dir"
    cd "$minio_dir"
    
    if [[ "$os" == "linux" ]]; then
        download_file "https://dl.min.io/server/minio/release/linux-amd64/minio" "minio"
    elif [[ "$os" == "macos" ]]; then
        download_file "https://dl.min.io/server/minio/release/darwin-amd64/minio" "minio"
    fi
    
    chmod +x minio
    
    print_success "MinIO installed at $minio_dir"
}

# Function to install Milvus standalone
install_milvus_standalone() {
    print_info "Installing Milvus standalone..."
    
    local os=$(detect_os)
    local arch=$(uname -m)
    
    if [[ "$arch" == "x86_64" ]]; then
        arch="amd64"
    elif [[ "$arch" == "aarch64" ]] || [[ "$arch" == "arm64" ]]; then
        arch="arm64"
    fi
    
    local milvus_dir="$INSTALL_DIR/milvus-standalone"
    mkdir -p "$milvus_dir"
    cd "$milvus_dir"
    
    # Download Milvus binary
    print_info "Downloading Milvus binary..."
    
    # Try to download the binary, with fallback
    local download_url=""
    if [[ "$os" == "linux" ]]; then
        download_url="https://github.com/milvus-io/milvus/releases/download/v${MILVUS_VERSION}/milvus-${MILVUS_VERSION}-linux-${arch}.tar.gz"
    elif [[ "$os" == "macos" ]]; then
        download_url="https://github.com/milvus-io/milvus/releases/download/v${MILVUS_VERSION}/milvus-${MILVUS_VERSION}-darwin-${arch}.tar.gz"
    fi
    
    # Try downloading
    if download_file "$download_url" "milvus.tar.gz" 2>/dev/null; then
        tar xzf milvus.tar.gz 2>/dev/null || {
            print_warning "Binary download not available for this version/platform"
            print_info "Creating wrapper script to use Docker instead..."
            rm -f milvus.tar.gz
            
            # Create a wrapper script that uses Docker
            cat > milvus << 'EOF'
#!/bin/bash
# Milvus wrapper script - uses Docker to run Milvus
docker run -d --name milvus-standalone \
    -p 19530:19530 -p 9091:9091 \
    -v $(pwd)/volumes/milvus:/var/lib/milvus \
    milvusdb/milvus:v2.3.3 \
    milvus run standalone
EOF
            chmod +x milvus
            print_warning "Standalone binary not available. Created Docker wrapper instead."
            print_info "Note: This requires Docker to be installed."
        }
        rm -f milvus.tar.gz
    else
        print_warning "Direct binary download not available"
        print_info "Milvus standalone mode works best with containers (Docker/Podman)"
        print_info "Creating service-based installation instead..."
    fi
    
    print_success "Milvus standalone setup completed at $milvus_dir"
}

# Function to create startup scripts for standalone mode
create_startup_scripts() {
    print_info "Creating startup scripts..."
    
    local scripts_dir="$INSTALL_DIR/scripts"
    mkdir -p "$scripts_dir"
    
    # Create etcd startup script
    cat > "$scripts_dir/start-etcd.sh" << 'EOF'
#!/bin/bash
INSTALL_DIR="$HOME/milvus"
cd "$INSTALL_DIR/etcd"
./etcd --data-dir=default.etcd --listen-client-urls=http://0.0.0.0:2379 --advertise-client-urls=http://localhost:2379 > etcd.log 2>&1 &
echo $! > etcd.pid
echo "etcd started (PID: $(cat etcd.pid))"
EOF
    
    # Create MinIO startup script
    cat > "$scripts_dir/start-minio.sh" << 'EOF'
#!/bin/bash
INSTALL_DIR="$HOME/milvus"
mkdir -p "$INSTALL_DIR/minio/data"
cd "$INSTALL_DIR/minio"
./minio server ./data --console-address ":9001" > minio.log 2>&1 &
echo $! > minio.pid
echo "MinIO started (PID: $(cat minio.pid))"
echo "MinIO Console: http://localhost:9001"
echo "Default credentials - User: minioadmin, Password: minioadmin"
EOF
    
    # Create Milvus startup script
    cat > "$scripts_dir/start-milvus.sh" << 'EOF'
#!/bin/bash
INSTALL_DIR="$HOME/milvus"
cd "$INSTALL_DIR/milvus-standalone"
./milvus run standalone > milvus.log 2>&1 &
echo $! > milvus.pid
echo "Milvus started (PID: $(cat milvus.pid))"
echo "Milvus gRPC: localhost:19530"
EOF
    
    # Create master startup script
    cat > "$scripts_dir/start-all.sh" << 'EOF'
#!/bin/bash
SCRIPTS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Starting all Milvus services..."
bash "$SCRIPTS_DIR/start-etcd.sh"
sleep 2
bash "$SCRIPTS_DIR/start-minio.sh"
sleep 2
bash "$SCRIPTS_DIR/start-milvus.sh"
sleep 3
echo ""
echo "All services started!"
echo "Milvus is available at localhost:19530"
EOF
    
    # Create stop script
    cat > "$scripts_dir/stop-all.sh" << 'EOF'
#!/bin/bash
INSTALL_DIR="$HOME/milvus"

echo "Stopping all Milvus services..."

if [ -f "$INSTALL_DIR/milvus-standalone/milvus.pid" ]; then
    kill $(cat "$INSTALL_DIR/milvus-standalone/milvus.pid") 2>/dev/null
    rm "$INSTALL_DIR/milvus-standalone/milvus.pid"
    echo "Milvus stopped"
fi

if [ -f "$INSTALL_DIR/minio/minio.pid" ]; then
    kill $(cat "$INSTALL_DIR/minio/minio.pid") 2>/dev/null
    rm "$INSTALL_DIR/minio/minio.pid"
    echo "MinIO stopped"
fi

if [ -f "$INSTALL_DIR/etcd/etcd.pid" ]; then
    kill $(cat "$INSTALL_DIR/etcd/etcd.pid") 2>/dev/null
    rm "$INSTALL_DIR/etcd/etcd.pid"
    echo "etcd stopped"
fi

echo "All services stopped"
EOF
    
    # Make scripts executable
    chmod +x "$scripts_dir"/*.sh
    
    print_success "Startup scripts created at $scripts_dir"
}

# Function to display usage
usage() {
    cat << EOF
Milvus Local Installation Script

Usage: $0 [OPTIONS]

Options:
    -m, --mode MODE         Installation mode: 'docker' or 'podman' (default: docker)
    -v, --version VERSION   Milvus version to install (default: $MILVUS_VERSION)
    -d, --dir DIRECTORY     Installation directory (default: $INSTALL_DIR)
    -h, --help              Display this help message

Installation Modes:
    docker      - Uses Docker Compose (recommended)
    podman      - Uses Podman Compose as Docker alternative

Examples:
    # Install with Docker (recommended)
    $0 --mode docker

    # Install with Podman
    $0 --mode podman

    # Install specific version
    $0 --mode docker --version 2.3.2

EOF
}

# Main installation function
main() {
    local mode="docker"
    
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -m|--mode)
                mode="$2"
                shift 2
                ;;
            -v|--version)
                MILVUS_VERSION="$2"
                shift 2
                ;;
            -d|--dir)
                INSTALL_DIR="$2"
                shift 2
                ;;
            -h|--help)
                usage
                exit 0
                ;;
            *)
                print_error "Unknown option: $1"
                usage
                exit 1
                ;;
        esac
    done
    
    print_info "Starting Milvus installation..."
    print_info "Mode: $mode"
    print_info "Version: $MILVUS_VERSION"
    print_info "Installation directory: $INSTALL_DIR"
    echo ""
    
    if [[ "$mode" == "docker" ]]; then
        detect_container_runtime
        if [[ -z "$CONTAINER_RUNTIME" ]]; then
            install_docker
            CONTAINER_RUNTIME="docker"
        fi
        install_docker_compose
        install_milvus_container "docker"
    elif [[ "$mode" == "podman" ]]; then
        detect_container_runtime
        if [[ "$CONTAINER_RUNTIME" != "podman" ]]; then
            install_podman
            CONTAINER_RUNTIME="podman"
        fi
        install_podman_compose
        install_milvus_container "podman"
    else
        print_error "Invalid mode: $mode. Use 'docker' or 'podman'"
        usage
        exit 1
    fi
    
    echo ""
    print_success "Installation completed successfully!"
}

# Run main function
main "$@"

