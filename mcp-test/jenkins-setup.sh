#!/bin/bash

# MeshRider Automation Testing - Jenkins Setup Script
# This script sets up Jenkins with the MeshRider automation testing pipeline

set -e

echo "🚀 MeshRider Jenkins Setup Script"
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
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

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root for security reasons"
   exit 1
fi

# Check system requirements
print_status "Checking system requirements..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

print_success "System requirements check passed"

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p jenkins_home
mkdir -p test_results
mkdir -p reports
mkdir -p logs
mkdir -p config
mkdir -p ssl
print_success "Directories created"

# Set up SSL certificates (self-signed for development)
print_status "Setting up SSL certificates..."
if [ ! -f ssl/cert.pem ] || [ ! -f ssl/key.pem ]; then
    openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
        -keyout ssl/key.pem \
        -out ssl/cert.pem \
        -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
    print_success "SSL certificates generated"
else
    print_warning "SSL certificates already exist, skipping generation"
fi

# Create Jenkins configuration
print_status "Setting up Jenkins configuration..."

# Create Jenkins job directory
mkdir -p jenkins_home/jobs/meshrider-automation

# Copy Jenkins configuration
if [ -f jenkins-config.xml ]; then
    cp jenkins-config.xml jenkins_home/jobs/meshrider-automation/config.xml
    print_success "Jenkins job configuration copied"
else
    print_warning "jenkins-config.xml not found, creating basic configuration"
    
    # Create basic Jenkins configuration
    cat > jenkins_home/jobs/meshrider-automation/config.xml << 'EOF'
<?xml version='1.1' encoding='UTF-8'?>
<flow-definition plugin="workflow-job@2.40">
  <description>MeshRider Automation Testing Pipeline</description>
  <keepDependencies>false</keepDependencies>
  <properties>
    <jenkins.model.BuildDiscarderProperty>
      <strategy class="hudson.tasks.LogRotator">
        <daysToKeep>30</daysToKeep>
        <numToKeep>50</numToKeep>
        <artifactDaysToKeep>7</artifactDaysToKeep>
        <artifactNumToKeep>10</artifactNumToKeep>
      </strategy>
    </jenkins.model.BuildDiscarderProperty>
  </properties>
  <definition class="org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition" plugin="workflow-cps@2.80">
    <script>pipeline {
    agent any
    stages {
        stage('Test') {
            steps {
                sh 'echo "MeshRider Automation Testing Pipeline"'
            }
        }
    }
}</script>
    <sandbox>true</sandbox>
  </definition>
  <triggers/>
  <disabled>false</disabled>
</flow-definition>
EOF
fi

# Set proper permissions
chmod -R 755 jenkins_home
chmod -R 755 test_results
chmod -R 755 reports
chmod -R 755 logs
chmod -R 755 config
chmod -R 600 ssl/*.pem

print_success "Jenkins configuration set up"

# Create environment file
print_status "Creating environment configuration..."
cat > .env << EOF
# MeshRider Automation Testing Environment
PYTHON_VERSION=3.8
PROJECT_NAME=MeshRider-Automation-Testing
TEST_ENVIRONMENT=staging
LOG_LEVEL=INFO

# Jenkins Configuration
JENKINS_ADMIN_USER=admin
JENKINS_ADMIN_PASSWORD=admin123
JENKINS_URL=http://localhost:8080

# Database Configuration
POSTGRES_DB=meshrider_testing
POSTGRES_USER=meshrider
POSTGRES_PASSWORD=meshrider123

# Redis Configuration
REDIS_URL=redis://redis:6379

# Security
SECRET_KEY=$(openssl rand -hex 32)
EOF

print_success "Environment configuration created"

# Build Docker images
print_status "Building Docker images..."
docker-compose build
print_success "Docker images built"

# Start services
print_status "Starting services..."
docker-compose up -d
print_success "Services started"

# Wait for services to be ready
print_status "Waiting for services to be ready..."
sleep 30

# Check service health
print_status "Checking service health..."

# Check Jenkins
if curl -f http://localhost:8080/login > /dev/null 2>&1; then
    print_success "Jenkins is running on http://localhost:8080"
else
    print_warning "Jenkins may not be ready yet, please check http://localhost:8080"
fi

# Check MeshRider Testing
if curl -f http://localhost:5000/health > /dev/null 2>&1; then
    print_success "MeshRider Testing is running on http://localhost:5000"
else
    print_warning "MeshRider Testing may not be ready yet, please check http://localhost:5000"
fi

# Display access information
echo ""
echo "🎉 Jenkins Setup Complete!"
echo "=========================="
echo ""
echo "📊 Access Information:"
echo "  Jenkins: http://localhost:8080"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo "  MeshRider Testing Dashboard: http://localhost:5000"
echo "  Nginx Proxy: http://localhost (redirects to testing dashboard)"
echo ""
echo "📋 Available Commands:"
echo "  Start services: docker-compose up -d"
echo "  Stop services: docker-compose down"
echo "  View logs: docker-compose logs -f"
echo "  Restart services: docker-compose restart"
echo ""
echo "🔧 Jenkins Job Configuration:"
echo "  Job Name: meshrider-automation"
echo "  Pipeline: Uses Jenkinsfile from repository"
echo "  Triggers: Nightly at 2 AM, Weekly on Sundays at 3 AM"
echo ""
echo "📁 Important Directories:"
echo "  Jenkins Home: ./jenkins_home"
echo "  Test Results: ./test_results"
echo "  Reports: ./reports"
echo "  Logs: ./logs"
echo ""
echo "⚠️  Security Notes:"
echo "  - Change default passwords in production"
echo "  - Use proper SSL certificates for production"
echo "  - Configure firewall rules as needed"
echo ""

print_success "Setup completed successfully!"
