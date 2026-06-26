#!/usr/bin/env python3
"""
Main Textile Business Management Server
Integrates all backend services into a unified platform
"""

import os
import sys
import json
import subprocess
import threading
import time
import signal
from datetime import datetime
from flask import Flask, jsonify, request, render_template_string, send_from_directory
from flask_cors import CORS
import requests
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

class MainServer:
    def __init__(self):
        self.services = {}
        self.service_threads = {}
        self.running = True
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Service configurations
        self.service_configs = {
            'revenue_analytics': {
                'script': 'ai_revenue_analytics.py',
                'port': 5002,
                'name': 'AI Revenue Analytics',
                'health_endpoint': '/api/revenue/overview'
            },
            'expense_tracker': {
                'script': 'advanced_expense_tracker.py', 
                'port': 5003,
                'name': 'Advanced Expense Tracker',
                'health_endpoint': '/api/expenses/overview'
            },
            'ml_models': {
                'script': 'models/production_api.py',
                'port': 5004,
                'name': 'ML Models API',
                'health_endpoint': '/api/ml/status'
            },
            'textile_analytics': {
                'script': 'complete_textile_analytics.py',
                'port': 5005,
                'name': 'Complete Textile Analytics',
                'health_endpoint': '/api/analytics/status'
            },
            'data_input': {
                'script': 'data_input_pages/json_file_manager.py',
                'port': 5006,
                'name': 'Data Input Manager',
                'health_endpoint': '/api/data/status'
            }
        }
        
        # Invoice app configuration
        self.invoice_config = {
            'name': 'Invoice Generator',
            'port': 8080,
            'path': 'invoice-generator/InvoiceApp',
            'main_class': 'com.mycompany.invoiceapp.InvoiceGenerator'
        }

    def start_python_service(self, service_name, config):
        """Start a Python service"""
        try:
            script_path = os.path.join(self.base_dir, config['script'])
            if not os.path.exists(script_path):
                logger.error(f"Script not found: {script_path}")
                return False
            
            logger.info(f"Starting {config['name']} on port {config['port']}")
            
            # Set environment variables
            env = os.environ.copy()
            env['FLASK_PORT'] = str(config['port'])
            env['PYTHONPATH'] = self.base_dir
            
            process = subprocess.Popen(
                [sys.executable, script_path],
                cwd=os.path.dirname(script_path) if '/' in config['script'] else self.base_dir,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.services[service_name] = {
                'process': process,
                'config': config,
                'status': 'starting',
                'start_time': datetime.now()
            }
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start {service_name}: {e}")
            return False

    def start_invoice_service(self):
        """Start the Java Invoice Generator service"""
        try:
            invoice_path = os.path.join(self.base_dir, self.invoice_config['path'])
            if not os.path.exists(invoice_path):
                logger.error(f"Invoice app path not found: {invoice_path}")
                return False
            
            logger.info(f"Starting {self.invoice_config['name']} on port {self.invoice_config['port']}")
            
            # Check if Maven is available
            pom_path = os.path.join(invoice_path, 'pom.xml')
            if os.path.exists(pom_path):
                # Use Maven to run
                process = subprocess.Popen(
                    ['mvn', 'exec:java', f'-Dexec.mainClass={self.invoice_config["main_class"]}'],
                    cwd=invoice_path,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
            else:
                # Try to run directly with Java
                classpath = os.path.join(invoice_path, 'target', 'classes')
                lib_path = os.path.join(invoice_path, 'lib', '*')
                
                process = subprocess.Popen(
                    ['java', '-cp', f'{classpath};{lib_path}', self.invoice_config['main_class']],
                    cwd=invoice_path,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            self.services['invoice_generator'] = {
                'process': process,
                'config': self.invoice_config,
                'status': 'starting',
                'start_time': datetime.now()
            }
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start Invoice Generator: {e}")
            return False

    def check_service_health(self, service_name):
        """Check if a service is healthy"""
        if service_name not in self.services:
            return False
        
        service = self.services[service_name]
        config = service['config']
        
        if service_name == 'invoice_generator':
            # For Java service, just check if process is running
            return service['process'].poll() is None
        
        try:
            # For Python services, check health endpoint
            url = f"http://localhost:{config['port']}{config['health_endpoint']}"
            response = requests.get(url, timeout=5)
            return response.status_code == 200
        except:
            return False

    def start_all_services(self):
        """Start all configured services"""
        logger.info("Starting all services...")
        
        # Start Python services
        for service_name, config in self.service_configs.items():
            if self.start_python_service(service_name, config):
                time.sleep(2)  # Give service time to start
        
        # Start Invoice service
        self.start_invoice_service()
        
        # Wait for services to initialize
        time.sleep(5)
        
        # Update service statuses
        self.update_service_statuses()

    def update_service_statuses(self):
        """Update the status of all services"""
        for service_name in self.services:
            if self.check_service_health(service_name):
                self.services[service_name]['status'] = 'running'
            else:
                process = self.services[service_name]['process']
                if process.poll() is not None:
                    self.services[service_name]['status'] = 'stopped'
                else:
                    self.services[service_name]['status'] = 'unhealthy'

    def stop_all_services(self):
        """Stop all running services"""
        logger.info("Stopping all services...")
        self.running = False
        
        for service_name, service in self.services.items():
            try:
                process = service['process']
                if process.poll() is None:
                    logger.info(f"Stopping {service['config']['name']}")
                    process.terminate()
                    
                    # Wait for graceful shutdown
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        logger.warning(f"Force killing {service_name}")
                        process.kill()
                        
            except Exception as e:
                logger.error(f"Error stopping {service_name}: {e}")

    def get_service_status(self):
        """Get status of all services"""
        self.update_service_statuses()
        
        status = {
            'main_server': {
                'status': 'running',
                'port': 5000,
                'uptime': str(datetime.now() - datetime.now().replace(second=0, microsecond=0))
            },
            'services': {}
        }
        
        for service_name, service in self.services.items():
            config = service['config']
            status['services'][service_name] = {
                'name': config['name'],
                'status': service['status'],
                'port': config.get('port', 'N/A'),
                'uptime': str(datetime.now() - service['start_time']),
                'healthy': self.check_service_health(service_name)
            }
        
        return status

# Initialize main server
main_server = MainServer()

# Main server routes
@app.route('/')
def dashboard():
    """Main dashboard"""
    dashboard_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Textile Business Management Platform</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
            .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; text-align: center; margin-bottom: 30px; }
            .services-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-bottom: 30px; }
            .service-card { background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .service-card h3 { margin-top: 0; color: #333; }
            .status-running { color: #28a745; }
            .status-stopped { color: #dc3545; }
            .status-starting { color: #ffc107; }
            .btn { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; margin: 5px; }
            .btn:hover { background: #0056b3; }
            .quick-links { background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .link-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 15px; }
            .link-card { background: #f8f9fa; padding: 15px; border-radius: 8px; text-align: center; }
            .link-card a { text-decoration: none; color: #007bff; font-weight: bold; }
        </style>
        <script>
            function refreshStatus() {
                fetch('/api/status')
                    .then(response => response.json())
                    .then(data => {
                        updateServiceStatus(data);
                    });
            }
            
            function updateServiceStatus(data) {
                for (const [serviceName, service] of Object.entries(data.services)) {
                    const statusElement = document.getElementById(`status-${serviceName}`);
                    if (statusElement) {
                        statusElement.textContent = service.status;
                        statusElement.className = `status-${service.status}`;
                    }
                }
            }
            
            setInterval(refreshStatus, 10000); // Refresh every 10 seconds
        </script>
    </head>
    <body>
        <div class="header">
            <h1>Textile Business Management Platform</h1>
            <p>Unified Backend Services Dashboard</p>
            <button class="btn" onclick="refreshStatus()">Refresh Status</button>
        </div>
        
        <div class="services-grid" id="services-grid">
            <!-- Services will be loaded here -->
        </div>
        
        <div class="quick-links">
            <h3>Quick Access Links</h3>
            <div class="link-grid">
                <div class="link-card">
                    <a href="/revenue_dashboard.html" target="_blank">Revenue Analytics</a>
                </div>
                <div class="link-card">
                    <a href="/data_input_pages/expense_input.html" target="_blank">Expense Input</a>
                </div>
                <div class="link-card">
                    <a href="/data_input_pages/income_input.html" target="_blank">Income Input</a>
                </div>
                <div class="link-card">
                    <a href="/data_input_pages/expense_tracker_dashboard.html" target="_blank">Expense Dashboard</a>
                </div>
                <div class="link-card">
                    <a href="http://localhost:8080" target="_blank">Invoice Generator</a>
                </div>
                <div class="link-card">
                    <a href="/api/status" target="_blank">API Status</a>
                </div>
            </div>
        </div>
        
        <script>
            // Load initial status
            refreshStatus();
            
            // Load services grid
            fetch('/api/status')
                .then(response => response.json())
                .then(data => {
                    const grid = document.getElementById('services-grid');
                    grid.innerHTML = '';
                    
                    for (const [serviceName, service] of Object.entries(data.services)) {
                        const card = document.createElement('div');
                        card.className = 'service-card';
                        card.innerHTML = `
                            <h3>${service.name}</h3>
                            <p><strong>Status:</strong> <span id="status-${serviceName}" class="status-${service.status}">${service.status}</span></p>
                            <p><strong>Port:</strong> ${service.port}</p>
                            <p><strong>Uptime:</strong> ${service.uptime}</p>
                            <p><strong>Healthy:</strong> ${service.healthy ? 'Yes' : 'No'}</p>
                        `;
                        grid.appendChild(card);
                    }
                });
        </script>
    </body>
    </html>
    """
    return dashboard_html

@app.route('/api/status')
def api_status():
    """Get status of all services"""
    return jsonify(main_server.get_service_status())

@app.route('/api/services/<service_name>/restart', methods=['POST'])
def restart_service(service_name):
    """Restart a specific service"""
    try:
        if service_name in main_server.services:
            # Stop the service
            service = main_server.services[service_name]
            process = service['process']
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=10)
            
            # Restart the service
            if service_name == 'invoice_generator':
                success = main_server.start_invoice_service()
            else:
                config = main_server.service_configs[service_name]
                success = main_server.start_python_service(service_name, config)
            
            if success:
                return jsonify({'status': 'success', 'message': f'{service_name} restarted'})
            else:
                return jsonify({'status': 'error', 'message': f'Failed to restart {service_name}'})
        else:
            return jsonify({'status': 'error', 'message': 'Service not found'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

# Proxy routes for services
@app.route('/api/revenue/<path:path>')
def proxy_revenue(path):
    """Proxy requests to revenue analytics service"""
    try:
        url = f"http://localhost:5002/api/revenue/{path}"
        response = requests.get(url, params=request.args)
        return response.json(), response.status_code
    except:
        return {'error': 'Revenue service unavailable'}, 503

@app.route('/api/expenses/<path:path>')
def proxy_expenses(path):
    """Proxy requests to expense tracker service"""
    try:
        url = f"http://localhost:5003/api/expenses/{path}"
        response = requests.get(url, params=request.args)
        return response.json(), response.status_code
    except:
        return {'error': 'Expense service unavailable'}, 503

@app.route('/api/ml/<path:path>')
def proxy_ml(path):
    """Proxy requests to ML models service"""
    try:
        url = f"http://localhost:5004/api/ml/{path}"
        response = requests.get(url, params=request.args)
        return response.json(), response.status_code
    except:
        return {'error': 'ML service unavailable'}, 503

@app.route('/api/analytics/<path:path>')
def proxy_analytics(path):
    """Proxy requests to textile analytics service"""
    try:
        url = f"http://localhost:5005/api/analytics/{path}"
        response = requests.get(url, params=request.args)
        return response.json(), response.status_code
    except:
        return {'error': 'Analytics service unavailable'}, 503

@app.route('/api/data/<path:path>')
def proxy_data(path):
    """Proxy requests to data input service"""
    try:
        url = f"http://localhost:5006/api/data/{path}"
        response = requests.get(url, params=request.args)
        return response.json(), response.status_code
    except:
        return {'error': 'Data service unavailable'}, 503

# Static file serving
@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory(main_server.base_dir, filename)

@app.route('/data_input_pages/<path:filename>')
def serve_data_input(filename):
    """Serve data input pages"""
    return send_from_directory(os.path.join(main_server.base_dir, 'data_input_pages'), filename)

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    logger.info("Received shutdown signal")
    main_server.stop_all_services()
    sys.exit(0)

if __name__ == '__main__':
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        logger.info("Starting Textile Business Management Platform")
        
        # Start all services
        main_server.start_all_services()
        
        logger.info("Main server starting on http://localhost:5000")
        logger.info("Dashboard available at: http://localhost:5000")
        
        # Start main Flask server
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
        
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        main_server.stop_all_services()