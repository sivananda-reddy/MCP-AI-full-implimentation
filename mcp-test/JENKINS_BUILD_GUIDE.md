# MeshRider Automation Testing - Jenkins Build Guide

This guide explains how to set up and use Jenkins for automated testing of the MeshRider automation testing framework.

## 🚀 Quick Start

### 1. Automated Setup (Recommended)

```bash
# Run the automated setup script
./jenkins-setup.sh
```

This script will:
- Check system requirements
- Create necessary directories
- Set up SSL certificates
- Configure Jenkins
- Build Docker images
- Start all services

### 2. Manual Setup

If you prefer manual setup or need to customize the configuration:

```bash
# Create directories
mkdir -p jenkins_home test_results reports logs config ssl

# Generate SSL certificates
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout ssl/key.pem \
    -out ssl/cert.pem \
    -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"

# Build and start services
docker-compose up -d
```

## 📊 Access Points

After setup, you can access:

- **Jenkins Dashboard**: http://localhost:8080
  - Username: `admin`
  - Password: `admin123`
- **MeshRider Testing Dashboard**: http://localhost:5000
- **Nginx Proxy**: http://localhost (redirects to testing dashboard)

## 🔧 Jenkins Pipeline Configuration

### Pipeline Stages

The Jenkins pipeline includes the following stages:

1. **Checkout & Setup**
   - Clone repository
   - Create necessary directories
   - Display build information

2. **Environment Setup**
   - Python environment setup
   - Docker environment (for release/nightly builds)
   - Install dependencies

3. **Code Quality & Linting**
   - Python linting with flake8
   - Syntax error checking
   - Security scanning with bandit

4. **Test Execution** (Parallel)
   - MCP Foundation Tests
   - System Validation Tests
   - Enhanced Test Suite

5. **Test Reporting**
   - Generate HTML reports
   - Create test summaries
   - Archive results

6. **Docker Testing** (Release/Nightly only)
   - Run tests in Docker containers
   - Validate containerized execution

7. **Artifact Collection**
   - Collect test results
   - Archive build artifacts
   - Create build summaries

### Build Parameters

The pipeline supports the following parameters:

- **BUILD_TYPE**: `nightly`, `release`, `development`
- **RUN_SYSTEM_VALIDATION**: Enable/disable system validation tests
- **RUN_MCP_FOUNDATION**: Enable/disable MCP Foundation tests
- **GENERATE_WEB_REPORT**: Enable/disable web report generation
- **TEST_ENVIRONMENT**: `staging`, `production`, `development`

### Triggers

- **Nightly Build**: Every day at 2:00 AM
- **Weekly Build**: Every Sunday at 3:00 AM
- **SCM Trigger**: Every 15 minutes (for development)

## 🐳 Docker Configuration

### Services

The Docker Compose setup includes:

- **meshrider-testing**: Main testing application
- **jenkins**: Jenkins server
- **nginx**: Reverse proxy and load balancer
- **redis**: Caching and session storage
- **postgres**: Database for test results

### Environment Variables

Key environment variables:

```bash
PYTHON_VERSION=3.8
PROJECT_NAME=MeshRider-Automation-Testing
TEST_ENVIRONMENT=staging
LOG_LEVEL=INFO
```

## 📋 Build Types

### Nightly Builds

- **Schedule**: Daily at 2:00 AM
- **Purpose**: Comprehensive testing
- **Includes**: All test suites, Docker testing, full reporting
- **Duration**: ~30-45 minutes

### Release Builds

- **Trigger**: Manual or scheduled
- **Purpose**: Production-ready validation
- **Includes**: All test suites, security scanning, Docker testing
- **Duration**: ~45-60 minutes

### Development Builds

- **Trigger**: SCM changes or manual
- **Purpose**: Quick validation
- **Includes**: Core test suites, basic reporting
- **Duration**: ~15-20 minutes

## 📊 Test Results and Reporting

### Test Results Location

- **Jenkins**: Built-in test result publishing
- **HTML Reports**: Available in Jenkins dashboard
- **Artifacts**: Archived for each build
- **Logs**: Available in Jenkins console

### Report Types

1. **MCP Foundation Results**
   - Device discovery results
   - AI scenario generation
   - Test execution summaries

2. **System Validation Results**
   - Interface status checks
   - Process monitoring
   - Resource usage validation

3. **Enhanced Test Suite Results**
   - Combined results
   - Overall success rates
   - Detailed failure analysis

## 🔧 Customization

### Adding New Test Cases

1. Add test cases to `system_validation_tests.py`
2. Update the Jenkins pipeline if needed
3. Test locally before committing

### Modifying Build Schedule

Edit the `triggers` section in `Jenkinsfile`:

```groovy
triggers {
    cron('0 2 * * *')  // Daily at 2 AM
    cron('0 3 * * 0')  // Weekly on Sunday at 3 AM
}
```

### Environment-Specific Configuration

Create environment-specific configuration files:

```bash
# Development
cp .env .env.development

# Staging
cp .env .env.staging

# Production
cp .env .env.production
```

## 🚨 Troubleshooting

### Common Issues

1. **Jenkins Not Starting**
   ```bash
   # Check Docker logs
   docker-compose logs jenkins
   
   # Restart Jenkins
   docker-compose restart jenkins
   ```

2. **Tests Failing**
   ```bash
   # Check test logs
   docker-compose logs meshrider-testing
   
   # Run tests manually
   docker-compose exec meshrider-testing python3 system_validation_tests.py
   ```

3. **Port Conflicts**
   ```bash
   # Check port usage
   netstat -tulpn | grep :8080
   netstat -tulpn | grep :5000
   
   # Modify ports in docker-compose.yml
   ```

### Log Locations

- **Jenkins Logs**: `docker-compose logs jenkins`
- **Application Logs**: `docker-compose logs meshrider-testing`
- **Nginx Logs**: `docker-compose logs nginx`
- **Build Logs**: Available in Jenkins dashboard

## 🔒 Security Considerations

### Production Deployment

1. **Change Default Passwords**
   ```bash
   # Update .env file
   JENKINS_ADMIN_PASSWORD=your_secure_password
   POSTGRES_PASSWORD=your_secure_password
   ```

2. **Use Proper SSL Certificates**
   ```bash
   # Replace self-signed certificates
   cp your_cert.pem ssl/cert.pem
   cp your_key.pem ssl/key.pem
   ```

3. **Configure Firewall**
   ```bash
   # Allow only necessary ports
   ufw allow 80/tcp
   ufw allow 443/tcp
   ufw deny 8080/tcp  # Restrict Jenkins access
   ```

### Access Control

- Use Jenkins role-based access control
- Implement network segmentation
- Regular security updates
- Monitor access logs

## 📈 Monitoring and Maintenance

### Health Checks

The setup includes health checks for all services:

```bash
# Check service health
docker-compose ps

# View health status
curl http://localhost:5000/health
```

### Backup Strategy

```bash
# Backup Jenkins configuration
tar -czf jenkins_backup_$(date +%Y%m%d).tar.gz jenkins_home/

# Backup test results
tar -czf test_results_backup_$(date +%Y%m%d).tar.gz test_results/
```

### Updates

```bash
# Update Docker images
docker-compose pull
docker-compose up -d

# Update Jenkins plugins
# Access Jenkins > Manage Jenkins > Manage Plugins
```

## 📞 Support

For issues or questions:

1. Check the logs first
2. Review this documentation
3. Check the Jenkins console output
4. Verify Docker service status

## 🎯 Best Practices

1. **Regular Monitoring**: Check build status daily
2. **Test Coverage**: Ensure all test cases are covered
3. **Documentation**: Keep test documentation updated
4. **Security**: Regular security updates and audits
5. **Performance**: Monitor build times and optimize as needed

---

**Note**: This setup is designed for development and staging environments. For production deployment, additional security measures and configuration adjustments are recommended.
