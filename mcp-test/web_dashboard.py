#!/usr/bin/env python3
"""
MeshRider Test Results Web Dashboard

A Flask web application to display test results from the MeshRider automation system
in a beautiful, interactive web interface.
"""

from flask import Flask, render_template, jsonify, request, redirect, url_for
import json
import os
import glob
from datetime import datetime
import asyncio
import subprocess
from typing import Dict, List, Any

app = Flask(__name__)

class TestResultManager:
    """Manages test results and provides data for the web interface"""
    
    def __init__(self):
        self.results_dir = "."
        self.result_files = [
            "demo_results.json",
            "openwrt_test_results.json", 
            "enhanced_openwrt_test_results.json",
            "meshrider_automation_report.json",
            "test_report.json",
            "meshrider_test_results.json",
            "enhanced_mcp_test_results.json"
        ]
        
        # Also look for dynamic result files
        self.dynamic_patterns = [
            "system_validation_results_*.json",
            "integrated_functional_test_results_*.json", 
            "enhanced_pipeline_report_*.json",
            "*_test_results.json",
            "*_results.json"
        ]
    
    def get_available_results(self) -> List[Dict[str, Any]]:
        """Get list of available test result files"""
        available_results = []
        
        # Check predefined result files
        for filename in self.result_files:
            filepath = os.path.join(self.results_dir, filename)
            if os.path.exists(filepath):
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                    
                    # Get file stats
                    stat = os.stat(filepath)
                    
                    available_results.append({
                        "filename": filename,
                        "filepath": filepath,
                        "size": stat.st_size,
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "type": self._get_result_type(filename),
                        "summary": self._extract_summary(data, filename)
                    })
                except Exception as e:
                    available_results.append({
                        "filename": filename,
                        "filepath": filepath,
                        "error": str(e),
                        "type": self._get_result_type(filename)
                    })
        
        # Check for dynamic result files using patterns
        for pattern in self.dynamic_patterns:
            matching_files = glob.glob(os.path.join(self.results_dir, pattern))
            for filepath in matching_files:
                filename = os.path.basename(filepath)
                
                # Skip if already processed
                if any(r["filename"] == filename for r in available_results):
                    continue
                
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                    
                    # Get file stats
                    stat = os.stat(filepath)
                    
                    available_results.append({
                        "filename": filename,
                        "filepath": filepath,
                        "size": stat.st_size,
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "type": self._get_result_type(filename),
                        "summary": self._extract_summary(data, filename)
                    })
                except Exception as e:
                    available_results.append({
                        "filename": filename,
                        "filepath": filepath,
                        "error": str(e),
                        "type": self._get_result_type(filename)
                    })
        
        # Sort by modification time (newest first)
        available_results.sort(key=lambda x: x.get("modified", ""), reverse=True)
        
        return available_results
    
    def _get_result_type(self, filename: str) -> str:
        """Get the type of test result file"""
        if "demo" in filename:
            return "Demo Results"
        elif "openwrt" in filename:
            return "OpenWrt Tests"
        elif "automation" in filename:
            return "Automation Report"
        elif "test_report" in filename:
            return "Test Report"
        elif "system_validation" in filename:
            return "System Validation Tests"
        elif "integrated_functional" in filename:
            return "Integrated Functional Tests"
        elif "enhanced_pipeline" in filename:
            return "Enhanced Pipeline Report"
        elif "meshrider_test" in filename:
            return "MCP Foundation Tests"
        elif "enhanced_mcp" in filename:
            return "Enhanced MCP Tests"
        else:
            return "Test Results"
    
    def _extract_summary(self, data: Dict[str, Any], filename: str) -> Dict[str, Any]:
        """Extract summary information from test results"""
        if "demo" in filename:
            return {
                "total_devices": data.get("summary", {}).get("total_devices", 0),
                "total_scenarios": data.get("summary", {}).get("total_scenarios", 0),
                "success_rate": data.get("summary", {}).get("success_rate", 0),
                "overall_status": data.get("summary", {}).get("overall_status", "Unknown")
            }
        elif "openwrt" in filename:
            return {
                "total_tests": data.get("total_tests", 0),
                "successful_tests": data.get("successful_tests", 0),
                "success_rate": data.get("success_rate", 0),
                "execution_time": data.get("execution_time", 0)
            }
        elif "automation" in filename:
            return {
                "total_devices": data.get("summary", {}).get("total_devices", 0),
                "total_scenarios": data.get("summary", {}).get("total_scenarios", 0),
                "success_rate": data.get("summary", {}).get("success_rate", 0),
                "overall_status": data.get("summary", {}).get("overall_status", "Unknown")
            }
        elif "system_validation" in filename:
            return {
                "total_tests": data.get("summary", {}).get("total_tests", 0),
                "passed_tests": data.get("summary", {}).get("passed_tests", 0),
                "failed_tests": data.get("summary", {}).get("failed_tests", 0),
                "success_rate": data.get("summary", {}).get("success_rate", 0),
                "overall_status": data.get("summary", {}).get("overall_status", "Unknown")
            }
        elif "integrated_functional" in filename:
            return {
                "total_tests": data.get("summary", {}).get("total_tests", 0),
                "passed_tests": data.get("summary", {}).get("passed_tests", 0),
                "failed_tests": data.get("summary", {}).get("failed_tests", 0),
                "error_tests": data.get("summary", {}).get("error_tests", 0),
                "success_rate": data.get("summary", {}).get("success_rate", 0),
                "overall_status": data.get("summary", {}).get("overall_status", "Unknown")
            }
        elif "enhanced_pipeline" in filename:
            return {
                "stages_completed": data.get("pipeline_summary", {}).get("stages_completed", 0),
                "stages_failed": data.get("pipeline_summary", {}).get("stages_failed", 0),
                "duration_minutes": data.get("pipeline_summary", {}).get("duration_minutes", 0),
                "overall_status": data.get("pipeline_summary", {}).get("overall_status", "Unknown")
            }
        elif "meshrider_test" in filename:
            return {
                "total_devices": data.get("summary", {}).get("total_devices", 0),
                "total_scenarios": data.get("summary", {}).get("total_scenarios", 0),
                "passed_scenarios": data.get("summary", {}).get("passed_scenarios", 0),
                "success_rate": data.get("summary", {}).get("success_rate", 0),
                "overall_status": data.get("summary", {}).get("overall_status", "Unknown")
            }
        else:
            return {"message": "Summary not available"}
    
    def get_detailed_results(self, filename: str) -> Dict[str, Any]:
        """Get detailed results for a specific file"""
        filepath = os.path.join(self.results_dir, filename)
        
        if not os.path.exists(filepath):
            return {"error": "File not found"}
        
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            return {
                "filename": filename,
                "data": data,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": f"Error reading file: {str(e)}"}
    
    async def run_live_test(self, test_type: str) -> Dict[str, Any]:
        """Run a live test and return results"""
        try:
            if test_type == "demo":
                result = await asyncio.create_subprocess_exec(
                    "python3", "demo.py",
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await result.communicate()
                
                return {
                    "success": result.returncode == 0,
                    "stdout": stdout.decode('utf-8'),
                    "stderr": stderr.decode('utf-8'),
                    "timestamp": datetime.now().isoformat()
                }
            
            elif test_type == "openwrt":
                result = await asyncio.create_subprocess_exec(
                    "python3", "enhanced_openwrt_tests.py",
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await result.communicate()
                
                return {
                    "success": result.returncode == 0,
                    "stdout": stdout.decode('utf-8'),
                    "stderr": stderr.decode('utf-8'),
                    "timestamp": datetime.now().isoformat()
                }
            
            else:
                return {"error": f"Unknown test type: {test_type}"}
                
        except Exception as e:
            return {"error": f"Error running test: {str(e)}"}

# Initialize the result manager
result_manager = TestResultManager()

@app.route('/')
def index():
    """Main dashboard page"""
    available_results = result_manager.get_available_results()
    
    # Calculate overall statistics
    total_files = len(available_results)
    successful_files = sum(1 for r in available_results if "error" not in r)
    
    return render_template('dashboard.html', 
                         results=available_results,
                         total_files=total_files,
                         successful_files=successful_files)

@app.route('/results/<filename>')
def view_results(filename):
    """View detailed results for a specific file"""
    detailed_results = result_manager.get_detailed_results(filename)
    return render_template('results.html', 
                         results=detailed_results,
                         filename=filename)

@app.route('/api/results/<filename>')
def api_results(filename):
    """API endpoint to get results as JSON"""
    detailed_results = result_manager.get_detailed_results(filename)
    return jsonify(detailed_results)

@app.route('/api/run_test', methods=['POST'])
def api_run_test():
    """API endpoint to run a live test"""
    data = request.get_json()
    test_type = data.get('test_type', 'demo')
    
    # Run the test asynchronously
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        result = loop.run_until_complete(result_manager.run_live_test(test_type))
    finally:
        loop.close()
    
    return jsonify(result)

@app.route('/api/refresh')
def api_refresh():
    """API endpoint to refresh available results"""
    available_results = result_manager.get_available_results()
    return jsonify(available_results)

def create_templates():
    """Create HTML template files"""
    
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    # Create dashboard template
    dashboard_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MeshRider Test Results Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        .card {
            transition: transform 0.2s;
            margin-bottom: 20px;
        }
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        .status-success { color: #28a745; }
        .status-failed { color: #dc3545; }
        .status-warning { color: #ffc107; }
        .progress {
            height: 25px;
        }
        .navbar-brand {
            font-weight: bold;
        }
        .refresh-btn {
            cursor: pointer;
        }
        .refresh-btn:hover {
            color: #007bff;
        }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="#">
                <i class="fas fa-wifi me-2"></i>MeshRider Test Dashboard
            </a>
            <div class="navbar-nav ms-auto">
                <span class="navbar-text">
                    <i class="fas fa-sync-alt refresh-btn me-2" onclick="refreshResults()"></i>
                    Last updated: <span id="last-updated">{{ last_updated }}</span>
                </span>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        <!-- Statistics Cards -->
        <div class="row mb-4">
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <i class="fas fa-file-alt fa-2x text-primary mb-2"></i>
                        <h5 class="card-title">{{ total_files }}</h5>
                        <p class="card-text">Total Result Files</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <i class="fas fa-check-circle fa-2x text-success mb-2"></i>
                        <h5 class="card-title">{{ successful_files }}</h5>
                        <p class="card-text">Successful Files</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <i class="fas fa-clock fa-2x text-info mb-2"></i>
                        <h5 class="card-title" id="current-time">{{ current_time }}</h5>
                        <p class="card-text">Current Time</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <i class="fas fa-server fa-2x text-warning mb-2"></i>
                        <h5 class="card-title">10.223.8.241</h5>
                        <p class="card-text">OpenWrt Device</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Live Test Controls -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5><i class="fas fa-play-circle me-2"></i>Live Test Controls</h5>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-6">
                                <button class="btn btn-primary btn-lg w-100" onclick="runTest('demo')">
                                    <i class="fas fa-rocket me-2"></i>Run Demo Test
                                </button>
                            </div>
                            <div class="col-md-6">
                                <button class="btn btn-success btn-lg w-100" onclick="runTest('openwrt')">
                                    <i class="fas fa-wifi me-2"></i>Run OpenWrt Test
                                </button>
                            </div>
                        </div>
                        <div id="test-output" class="mt-3" style="display: none;">
                            <div class="alert alert-info">
                                <i class="fas fa-spinner fa-spin me-2"></i>
                                <span id="test-status">Running test...</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Results Grid -->
        <div class="row">
            <div class="col-12">
                <h3><i class="fas fa-list me-2"></i>Test Results</h3>
            </div>
        </div>

        <div class="row" id="results-container">
            {% for result in results %}
            <div class="col-md-6 col-lg-4">
                <div class="card h-100">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <h6 class="mb-0">
                            <i class="fas fa-file-code me-2"></i>{{ result.type }}
                        </h6>
                        <span class="badge {% if 'error' in result %}bg-danger{% else %}bg-success{% endif %}">
                            {% if 'error' in result %}Error{% else %}Success{% endif %}
                        </span>
                    </div>
                    <div class="card-body">
                        <h6 class="card-title">{{ result.filename }}</h6>
                        <p class="card-text">
                            <small class="text-muted">
                                <i class="fas fa-clock me-1"></i>
                                Modified: {{ result.modified[:19] if result.modified else 'Unknown' }}
                            </small>
                        </p>
                        
                        {% if 'summary' in result %}
                        <div class="mt-3">
                            {% if result.summary.total_devices is defined %}
                            <div class="d-flex justify-content-between">
                                <span>Devices:</span>
                                <strong>{{ result.summary.total_devices }}</strong>
                            </div>
                            {% endif %}
                            
                            {% if result.summary.total_tests is defined %}
                            <div class="d-flex justify-content-between">
                                <span>Tests:</span>
                                <strong>{{ result.summary.total_tests }}</strong>
                            </div>
                            {% endif %}
                            
                            {% if result.summary.success_rate is defined %}
                            <div class="mt-2">
                                <div class="d-flex justify-content-between">
                                    <span>Success Rate:</span>
                                    <strong>{{ "%.1f"|format(result.summary.success_rate * 100) }}%</strong>
                                </div>
                                <div class="progress mt-1">
                                    <div class="progress-bar {% if result.summary.success_rate >= 0.8 %}bg-success{% elif result.summary.success_rate >= 0.6 %}bg-warning{% else %}bg-danger{% endif %}" 
                                         style="width: {{ result.summary.success_rate * 100 }}%"></div>
                                </div>
                            </div>
                            {% endif %}
                        </div>
                        {% endif %}
                    </div>
                    <div class="card-footer">
                        <a href="/results/{{ result.filename }}" class="btn btn-outline-primary btn-sm w-100">
                            <i class="fas fa-eye me-1"></i>View Details
                        </a>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>

        {% if not results %}
        <div class="row">
            <div class="col-12">
                <div class="alert alert-info text-center">
                    <i class="fas fa-info-circle fa-2x mb-3"></i>
                    <h5>No test results found</h5>
                    <p>Run some tests to see results here.</p>
                    <button class="btn btn-primary" onclick="runTest('demo')">
                        <i class="fas fa-play me-2"></i>Run Demo Test
                    </button>
                </div>
            </div>
        </div>
        {% endif %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Update current time
        function updateTime() {
            const now = new Date();
            document.getElementById('current-time').textContent = now.toLocaleTimeString();
        }
        
        setInterval(updateTime, 1000);
        updateTime();

        // Refresh results
        function refreshResults() {
            fetch('/api/refresh')
                .then(response => response.json())
                .then(data => {
                    location.reload();
                })
                .catch(error => {
                    console.error('Error refreshing results:', error);
                });
        }

        // Run live test
        function runTest(testType) {
            const outputDiv = document.getElementById('test-output');
            const statusSpan = document.getElementById('test-status');
            
            outputDiv.style.display = 'block';
            statusSpan.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Running ' + testType + ' test...';
            
            fetch('/api/run_test', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({test_type: testType})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    statusSpan.innerHTML = '<i class="fas fa-check-circle me-2 text-success"></i>Test completed successfully!';
                    setTimeout(() => {
                        location.reload();
                    }, 2000);
                } else {
                    statusSpan.innerHTML = '<i class="fas fa-exclamation-triangle me-2 text-warning"></i>Test completed with warnings.';
                }
            })
            .catch(error => {
                statusSpan.innerHTML = '<i class="fas fa-times-circle me-2 text-danger"></i>Test failed: ' + error.message;
            });
        }

        // Auto-refresh every 30 seconds
        setInterval(refreshResults, 30000);
    </script>
</body>
</html>'''
    
    # Create results template
    results_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Results - {{ filename }}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        .json-viewer {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 0.375rem;
            padding: 1rem;
            font-family: 'Courier New', monospace;
            font-size: 0.875rem;
            max-height: 600px;
            overflow-y: auto;
        }
        .nav-link {
            cursor: pointer;
        }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="/">
                <i class="fas fa-wifi me-2"></i>MeshRider Test Dashboard
            </a>
            <div class="navbar-nav ms-auto">
                <a class="nav-link" href="/">
                    <i class="fas fa-arrow-left me-2"></i>Back to Dashboard
                </a>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        <div class="row">
            <div class="col-12">
                <div class="d-flex justify-content-between align-items-center mb-4">
                    <h2><i class="fas fa-file-code me-2"></i>{{ filename }}</h2>
                    <div>
                        <button class="btn btn-outline-primary" onclick="downloadResults()">
                            <i class="fas fa-download me-2"></i>Download JSON
                        </button>
                    </div>
                </div>

                {% if results.error %}
                <div class="alert alert-danger">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    {{ results.error }}
                </div>
                {% else %}
                
                <!-- Navigation Tabs -->
                <ul class="nav nav-tabs" id="resultsTabs" role="tablist">
                    <li class="nav-item" role="presentation">
                        <button class="nav-link active" id="summary-tab" data-bs-toggle="tab" data-bs-target="#summary" type="button" role="tab">
                            <i class="fas fa-chart-bar me-2"></i>Summary
                        </button>
                    </li>
                    <li class="nav-item" role="presentation">
                        <button class="nav-link" id="details-tab" data-bs-toggle="tab" data-bs-target="#details" type="button" role="tab">
                            <i class="fas fa-list me-2"></i>Details
                        </button>
                    </li>
                    <li class="nav-item" role="presentation">
                        <button class="nav-link" id="raw-tab" data-bs-toggle="tab" data-bs-target="#raw" type="button" role="tab">
                            <i class="fas fa-code me-2"></i>Raw JSON
                        </button>
                    </li>
                </ul>

                <!-- Tab Content -->
                <div class="tab-content mt-3" id="resultsTabContent">
                    <!-- Summary Tab -->
                    <div class="tab-pane fade show active" id="summary" role="tabpanel">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title">Test Summary</h5>
                                <div id="summary-content">
                                    <!-- Summary content will be populated by JavaScript -->
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Details Tab -->
                    <div class="tab-pane fade" id="details" role="tabpanel">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title">Detailed Results</h5>
                                <div id="details-content">
                                    <!-- Details content will be populated by JavaScript -->
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Raw JSON Tab -->
                    <div class="tab-pane fade" id="raw" role="tabpanel">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title">Raw JSON Data</h5>
                                <div class="json-viewer" id="raw-json">
                                    <!-- Raw JSON will be populated by JavaScript -->
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                {% endif %}
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Load and display results
        const resultsData = {{ results.data | tojson | safe }};
        
        function displaySummary() {
            const summaryDiv = document.getElementById('summary-content');
            let html = '';
            
            if (resultsData.summary) {
                const summary = resultsData.summary;
                html += '<div class="row">';
                
                if (summary.total_devices !== undefined) {
                    html += '<div class="col-md-3 mb-3"><div class="text-center"><h4 class="text-primary">' + summary.total_devices + '</h4><p>Total Devices</p></div></div>';
                }
                if (summary.total_tests !== undefined) {
                    html += '<div class="col-md-3 mb-3"><div class="text-center"><h4 class="text-info">' + summary.total_tests + '</h4><p>Total Tests</p></div></div>';
                }
                if (summary.successful_tests !== undefined) {
                    html += '<div class="col-md-3 mb-3"><div class="text-center"><h4 class="text-success">' + summary.successful_tests + '</h4><p>Successful Tests</p></div></div>';
                }
                if (summary.success_rate !== undefined) {
                    const percentage = (summary.success_rate * 100).toFixed(1);
                    const colorClass = summary.success_rate >= 0.8 ? 'text-success' : summary.success_rate >= 0.6 ? 'text-warning' : 'text-danger';
                    html += '<div class="col-md-3 mb-3"><div class="text-center"><h4 class="' + colorClass + '">' + percentage + '%</h4><p>Success Rate</p></div></div>';
                }
                
                html += '</div>';
                
                if (summary.overall_status) {
                    html += '<div class="alert alert-info"><strong>Overall Status:</strong> ' + summary.overall_status + '</div>';
                }
            }
            
            summaryDiv.innerHTML = html;
        }
        
        function displayDetails() {
            const detailsDiv = document.getElementById('details-content');
            let html = '';
            
            // Display results in a structured way
            for (const [key, value] of Object.entries(resultsData)) {
                if (key !== 'summary' && key !== 'timestamp') {
                    html += '<div class="mb-4"><h6>' + key.replace(/_/g, ' ').toUpperCase() + '</h6>';
                    html += '<pre class="bg-light p-3 rounded">' + JSON.stringify(value, null, 2) + '</pre></div>';
                }
            }
            
            detailsDiv.innerHTML = html;
        }
        
        function displayRawJson() {
            const rawDiv = document.getElementById('raw-json');
            rawDiv.textContent = JSON.stringify(resultsData, null, 2);
        }
        
        // Initialize displays
        displaySummary();
        displayDetails();
        displayRawJson();
        
        function downloadResults() {
            const dataStr = JSON.stringify(resultsData, null, 2);
            const dataBlob = new Blob([dataStr], {type: 'application/json'});
            const url = URL.createObjectURL(dataBlob);
            const link = document.createElement('a');
            link.href = url;
            link.download = '{{ filename }}';
            link.click();
            URL.revokeObjectURL(url);
        }
    </script>
</body>
</html>'''
    
    # Write templates to files
    with open('templates/dashboard.html', 'w') as f:
        f.write(dashboard_html)
    
    with open('templates/results.html', 'w') as f:
        f.write(results_html)

if __name__ == '__main__':
    # Create the HTML templates
    create_templates()
    
    print("🌐 Starting MeshRider Test Results Web Dashboard")
    print("📊 Dashboard will be available at: http://localhost:5000")
    print("🔧 Press Ctrl+C to stop the server")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
    """Create HTML template files"""
    
    # Create dashboard template
    dashboard_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MeshRider Test Results Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        .card {
            transition: transform 0.2s;
            margin-bottom: 20px;
        }
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        .status-success { color: #28a745; }
        .status-failed { color: #dc3545; }
        .status-warning { color: #ffc107; }
        .progress {
            height: 25px;
        }
        .navbar-brand {
            font-weight: bold;
        }
        .refresh-btn {
            cursor: pointer;
        }
        .refresh-btn:hover {
            color: #007bff;
        }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="#">
                <i class="fas fa-wifi me-2"></i>MeshRider Test Dashboard
            </a>
            <div class="navbar-nav ms-auto">
                <span class="navbar-text">
                    <i class="fas fa-sync-alt refresh-btn me-2" onclick="refreshResults()"></i>
                    Last updated: <span id="last-updated">{{ last_updated }}</span>
                </span>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        <!-- Statistics Cards -->
        <div class="row mb-4">
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <i class="fas fa-file-alt fa-2x text-primary mb-2"></i>
                        <h5 class="card-title">{{ total_files }}</h5>
                        <p class="card-text">Total Result Files</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <i class="fas fa-check-circle fa-2x text-success mb-2"></i>
                        <h5 class="card-title">{{ successful_files }}</h5>
                        <p class="card-text">Successful Files</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <i class="fas fa-clock fa-2x text-info mb-2"></i>
                        <h5 class="card-title" id="current-time">{{ current_time }}</h5>
                        <p class="card-text">Current Time</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <i class="fas fa-server fa-2x text-warning mb-2"></i>
                        <h5 class="card-title">10.223.8.241</h5>
                        <p class="card-text">OpenWrt Device</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Live Test Controls -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5><i class="fas fa-play-circle me-2"></i>Live Test Controls</h5>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-6">
                                <button class="btn btn-primary btn-lg w-100" onclick="runTest('demo')">
                                    <i class="fas fa-rocket me-2"></i>Run Demo Test
                                </button>
                            </div>
                            <div class="col-md-6">
                                <button class="btn btn-success btn-lg w-100" onclick="runTest('openwrt')">
                                    <i class="fas fa-wifi me-2"></i>Run OpenWrt Test
                                </button>
                            </div>
                        </div>
                        <div id="test-output" class="mt-3" style="display: none;">
                            <div class="alert alert-info">
                                <i class="fas fa-spinner fa-spin me-2"></i>
                                <span id="test-status">Running test...</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Results Grid -->
        <div class="row">
            <div class="col-12">
                <h3><i class="fas fa-list me-2"></i>Test Results</h3>
            </div>
        </div>

        <div class="row" id="results-container">
            {% for result in results %}
            <div class="col-md-6 col-lg-4">
                <div class="card h-100">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <h6 class="mb-0">
                            <i class="fas fa-file-code me-2"></i>{{ result.type }}
                        </h6>
                        <span class="badge {% if 'error' in result %}bg-danger{% else %}bg-success{% endif %}">
                            {% if 'error' in result %}Error{% else %}Success{% endif %}
                        </span>
                    </div>
                    <div class="card-body">
                        <h6 class="card-title">{{ result.filename }}</h6>
                        <p class="card-text">
                            <small class="text-muted">
                                <i class="fas fa-clock me-1"></i>
                                Modified: {{ result.modified[:19] if result.modified else 'Unknown' }}
                            </small>
                        </p>
                        
                        {% if 'summary' in result %}
                        <div class="mt-3">
                            {% if result.summary.total_devices is defined %}
                            <div class="d-flex justify-content-between">
                                <span>Devices:</span>
                                <strong>{{ result.summary.total_devices }}</strong>
                            </div>
                            {% endif %}
                            
                            {% if result.summary.total_tests is defined %}
                            <div class="d-flex justify-content-between">
                                <span>Tests:</span>
                                <strong>{{ result.summary.total_tests }}</strong>
                            </div>
                            {% endif %}
                            
                            {% if result.summary.success_rate is defined %}
                            <div class="mt-2">
                                <div class="d-flex justify-content-between">
                                    <span>Success Rate:</span>
                                    <strong>{{ "%.1f"|format(result.summary.success_rate * 100) }}%</strong>
                                </div>
                                <div class="progress mt-1">
                                    <div class="progress-bar {% if result.summary.success_rate >= 0.8 %}bg-success{% elif result.summary.success_rate >= 0.6 %}bg-warning{% else %}bg-danger{% endif %}" 
                                         style="width: {{ result.summary.success_rate * 100 }}%"></div>
                                </div>
                            </div>
                            {% endif %}
                        </div>
                        {% endif %}
                    </div>
                    <div class="card-footer">
                        <a href="/results/{{ result.filename }}" class="btn btn-outline-primary btn-sm w-100">
                            <i class="fas fa-eye me-1"></i>View Details
                        </a>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>

        {% if not results %}
        <div class="row">
            <div class="col-12">
                <div class="alert alert-info text-center">
                    <i class="fas fa-info-circle fa-2x mb-3"></i>
                    <h5>No test results found</h5>
                    <p>Run some tests to see results here.</p>
                    <button class="btn btn-primary" onclick="runTest('demo')">
                        <i class="fas fa-play me-2"></i>Run Demo Test
                    </button>
                </div>
            </div>
        </div>
        {% endif %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Update current time
        function updateTime() {
            const now = new Date();
            document.getElementById('current-time').textContent = now.toLocaleTimeString();
        }
        
        setInterval(updateTime, 1000);
        updateTime();

        // Refresh results
        function refreshResults() {
            fetch('/api/refresh')
                .then(response => response.json())
                .then(data => {
                    location.reload();
                })
                .catch(error => {
                    console.error('Error refreshing results:', error);
                });
        }

        // Run live test
        function runTest(testType) {
            const outputDiv = document.getElementById('test-output');
            const statusSpan = document.getElementById('test-status');
            
            outputDiv.style.display = 'block';
            statusSpan.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Running ' + testType + ' test...';
            
            fetch('/api/run_test', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({test_type: testType})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    statusSpan.innerHTML = '<i class="fas fa-check-circle me-2 text-success"></i>Test completed successfully!';
                    setTimeout(() => {
                        location.reload();
                    }, 2000);
                } else {
                    statusSpan.innerHTML = '<i class="fas fa-exclamation-triangle me-2 text-warning"></i>Test completed with warnings.';
                }
            })
            .catch(error => {
                statusSpan.innerHTML = '<i class="fas fa-times-circle me-2 text-danger"></i>Test failed: ' + error.message;
            });
        }

        // Auto-refresh every 30 seconds
        setInterval(refreshResults, 30000);
    </script>
</body>
</html>'''
    
    # Create results template
    results_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Results - {{ filename }}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        .json-viewer {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 0.375rem;
            padding: 1rem;
            font-family: 'Courier New', monospace;
            font-size: 0.875rem;
            max-height: 600px;
            overflow-y: auto;
        }
        .nav-link {
            cursor: pointer;
        }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="/">
                <i class="fas fa-wifi me-2"></i>MeshRider Test Dashboard
            </a>
            <div class="navbar-nav ms-auto">
                <a class="nav-link" href="/">
                    <i class="fas fa-arrow-left me-2"></i>Back to Dashboard
                </a>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        <div class="row">
            <div class="col-12">
                <div class="d-flex justify-content-between align-items-center mb-4">
                    <h2><i class="fas fa-file-code me-2"></i>{{ filename }}</h2>
                    <div>
                        <button class="btn btn-outline-primary" onclick="downloadResults()">
                            <i class="fas fa-download me-2"></i>Download JSON
                        </button>
                    </div>
                </div>

                {% if results.error %}
                <div class="alert alert-danger">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    {{ results.error }}
                </div>
                {% else %}
                
                <!-- Navigation Tabs -->
                <ul class="nav nav-tabs" id="resultsTabs" role="tablist">
                    <li class="nav-item" role="presentation">
                        <button class="nav-link active" id="summary-tab" data-bs-toggle="tab" data-bs-target="#summary" type="button" role="tab">
                            <i class="fas fa-chart-bar me-2"></i>Summary
                        </button>
                    </li>
                    <li class="nav-item" role="presentation">
                        <button class="nav-link" id="details-tab" data-bs-toggle="tab" data-bs-target="#details" type="button" role="tab">
                            <i class="fas fa-list me-2"></i>Details
                        </button>
                    </li>
                    <li class="nav-item" role="presentation">
                        <button class="nav-link" id="raw-tab" data-bs-toggle="tab" data-bs-target="#raw" type="button" role="tab">
                            <i class="fas fa-code me-2"></i>Raw JSON
                        </button>
                    </li>
                </ul>

                <!-- Tab Content -->
                <div class="tab-content mt-3" id="resultsTabContent">
                    <!-- Summary Tab -->
                    <div class="tab-pane fade show active" id="summary" role="tabpanel">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title">Test Summary</h5>
                                <div id="summary-content">
                                    <!-- Summary content will be populated by JavaScript -->
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Details Tab -->
                    <div class="tab-pane fade" id="details" role="tabpanel">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title">Detailed Results</h5>
                                <div id="details-content">
                                    <!-- Details content will be populated by JavaScript -->
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Raw JSON Tab -->
                    <div class="tab-pane fade" id="raw" role="tabpanel">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title">Raw JSON Data</h5>
                                <div class="json-viewer" id="raw-json">
                                    <!-- Raw JSON will be populated by JavaScript -->
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                {% endif %}
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Load and display results
        const resultsData = {{ results.data | tojson | safe }};
        
        function displaySummary() {
            const summaryDiv = document.getElementById('summary-content');
            let html = '';
            
            if (resultsData.summary) {
                const summary = resultsData.summary;
                html += '<div class="row">';
                
                if (summary.total_devices !== undefined) {
                    html += '<div class="col-md-3 mb-3"><div class="text-center"><h4 class="text-primary">' + summary.total_devices + '</h4><p>Total Devices</p></div></div>';
                }
                if (summary.total_tests !== undefined) {
                    html += '<div class="col-md-3 mb-3"><div class="text-center"><h4 class="text-info">' + summary.total_tests + '</h4><p>Total Tests</p></div></div>';
                }
                if (summary.successful_tests !== undefined) {
                    html += '<div class="col-md-3 mb-3"><div class="text-center"><h4 class="text-success">' + summary.successful_tests + '</h4><p>Successful Tests</p></div></div>';
                }
                if (summary.success_rate !== undefined) {
                    const percentage = (summary.success_rate * 100).toFixed(1);
                    const colorClass = summary.success_rate >= 0.8 ? 'text-success' : summary.success_rate >= 0.6 ? 'text-warning' : 'text-danger';
                    html += '<div class="col-md-3 mb-3"><div class="text-center"><h4 class="' + colorClass + '">' + percentage + '%</h4><p>Success Rate</p></div></div>';
                }
                
                html += '</div>';
                
                if (summary.overall_status) {
                    html += '<div class="alert alert-info"><strong>Overall Status:</strong> ' + summary.overall_status + '</div>';
                }
            }
            
            summaryDiv.innerHTML = html;
        }
        
        function displayDetails() {
            const detailsDiv = document.getElementById('details-content');
            let html = '';
            
            // Display results in a structured way
            for (const [key, value] of Object.entries(resultsData)) {
                if (key !== 'summary' && key !== 'timestamp') {
                    html += '<div class="mb-4"><h6>' + key.replace(/_/g, ' ').toUpperCase() + '</h6>';
                    html += '<pre class="bg-light p-3 rounded">' + JSON.stringify(value, null, 2) + '</pre></div>';
                }
            }
            
            detailsDiv.innerHTML = html;
        }
        
        function displayRawJson() {
            const rawDiv = document.getElementById('raw-json');
            rawDiv.textContent = JSON.stringify(resultsData, null, 2);
        }
        
        // Initialize displays
        displaySummary();
        displayDetails();
        displayRawJson();
        
        function downloadResults() {
            const dataStr = JSON.stringify(resultsData, null, 2);
            const dataBlob = new Blob([dataStr], {type: 'application/json'});
            const url = URL.createObjectURL(dataBlob);
            const link = document.createElement('a');
            link.href = url;
            link.download = '{{ filename }}';
            link.click();
            URL.revokeObjectURL(url);
        }
    </script>
</body>
</html>'''
    
    # Write templates to files
    with open('templates/dashboard.html', 'w') as f:
        f.write(dashboard_html)
    
    with open('templates/results.html', 'w') as f:
        f.write(results_html)
