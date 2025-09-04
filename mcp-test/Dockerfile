# MeshRider Automation Testing - Docker Container
FROM python:3.8-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    # Basic utilities
    curl \
    wget \
    git \
    vim \
    nano \
    # Network tools
    nmap \
    net-tools \
    iputils-ping \
    traceroute \
    # System monitoring
    procps \
    htop \
    iotop \
    # Hardware tools
    usbutils \
    pciutils \
    # Web browser dependencies (for Selenium)
    chromium \
    chromium-driver \
    # Additional tools
    sudo \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN useradd -m -s /bin/bash meshrider && \
    echo "meshrider ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . /app/

# Make scripts executable
RUN chmod +x *.py *.sh && \
    find . -name "*.py" -exec chmod +x {} \;

# Create necessary directories
RUN mkdir -p /app/test_results /app/reports /app/logs

# Set ownership to meshrider user
RUN chown -R meshrider:meshrider /app

# Switch to non-root user
USER meshrider

# Expose port for web dashboard
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python3 -c "import requests; requests.get('http://localhost:5000/health', timeout=5)" || exit 1

# Default command
CMD ["python3", "enhanced_mcp_test_runner.py"]

# Labels for metadata
LABEL maintainer="MeshRider Team"
LABEL description="MeshRider Automation Testing Framework"
LABEL version="1.0.0"
LABEL org.opencontainers.image.source="https://github.com/meshrider/automation-testing"
