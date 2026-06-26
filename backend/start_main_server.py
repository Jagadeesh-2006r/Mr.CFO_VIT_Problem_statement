#!/usr/bin/env python3
"""
Startup script for the Main Textile Business Management Server
Installs dependencies and starts all services
"""

import subprocess
import sys
import os
import time

def install_requirements():
    """Install all required packages"""
    requirements = [
        'flask==2.3.3',
        'flask-cors==4.0.0',
        'flask-jwt-extended==4.5.2',
        'pandas==2.1.1',
        'numpy==1.24.3',
        'scikit-learn==1.3.0',
        'joblib==1.3.2',
        'python-dateutil==2.8.2',
        'requests==2.31.0',
        'boto3==1.28.57'
    ]
    
    print("Installing required packages...")
    for package in requirements:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"OK Installed {package}")
        except subprocess.CalledProcessError as e:
            print(f"ERROR Failed to install {package}: {e}")
            return False
    
    print("OK All packages installed successfully!")
    return True

def check_java_installation():
    """Check if Java is installed for Invoice Generator"""
    try:
        result = subprocess.run(['java', '-version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("OK Java is installed")
            return True
        else:
            print("ERROR Java not found")
            return False
    except FileNotFoundError:
        print("ERROR Java not found in PATH")
        return False

def check_maven_installation():
    """Check if Maven is installed for Invoice Generator"""
    try:
        result = subprocess.run(['mvn', '-version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("OK Maven is installed")
            return True
        else:
            print("ERROR Maven not found")
            return False
    except FileNotFoundError:
        print("ERROR Maven not found in PATH")
        return False

def setup_invoice_app():
    """Setup the Invoice Generator application"""
    invoice_path = os.path.join(os.path.dirname(__file__), 'invoice-generator', 'InvoiceApp')
    
    if not os.path.exists(invoice_path):
        print("ERROR Invoice app directory not found")
        return False
    
    pom_path = os.path.join(invoice_path, 'pom.xml')
    if os.path.exists(pom_path) and check_maven_installation():
        print("Setting up Invoice Generator with Maven...")
        try:
            # Compile the project
            result = subprocess.run(['mvn', 'compile'], cwd=invoice_path, capture_output=True, text=True)
            if result.returncode == 0:
                print("OK Invoice Generator compiled successfully")
                return True
            else:
                print(f"ERROR Maven compile failed: {result.stderr}")
                return False
        except Exception as e:
            print(f"ERROR Error setting up Invoice Generator: {e}")
            return False
    else:
        print("WARNING Maven not available, Invoice Generator will use direct Java execution")
        return check_java_installation()

def create_sample_data():
    """Create sample data files if they don't exist"""
    
    # Create sample sales data
    sales_file = os.path.join(os.path.dirname(__file__), 'sales.json')
    if not os.path.exists(sales_file):
        sample_sales = [
            {
                "id": "sale_001",
                "date": "2024-01-15",
                "category": "Cotton Fabric",
                "material": "Cotton",
                "amount": 15000,
                "quantity": 50,
                "customer": "ABC Textiles",
                "product_name": "Premium Cotton Roll"
            },
            {
                "id": "sale_002",
                "date": "2024-01-20",
                "category": "Silk Fabric", 
                "material": "Silk",
                "amount": 25000,
                "quantity": 20,
                "customer": "Fashion House Ltd",
                "product_name": "Pure Silk Fabric"
            }
        ]
        
        with open(sales_file, 'w') as f:
            import json
            json.dump(sample_sales, f, indent=2)
        print("OK Created sample sales data")
    
    # Create sample expenses data
    expenses_file = os.path.join(os.path.dirname(__file__), 'data_input_pages', 'expenses.json')
    if not os.path.exists(expenses_file):
        sample_expenses = [
            {
                "id": "exp_001",
                "date": "2024-01-10",
                "category": "Fabric",
                "description": "Cotton fabric purchase",
                "amount": 8000,
                "payment_method": "Bank Transfer",
                "vendor": "Fabric Supplier Ltd"
            }
        ]
        
        os.makedirs(os.path.dirname(expenses_file), exist_ok=True)
        with open(expenses_file, 'w') as f:
            import json
            json.dump(sample_expenses, f, indent=2)
        print("OK Created sample expenses data")

def main():
    print("=" * 60)
    print("Textile Business Management Platform Setup")
    print("=" * 60)
    
    # Check current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"Working directory: {current_dir}")
    
    # Install Python requirements
    if not install_requirements():
        print("✗ Failed to install Python requirements")
        return False
    
    # Setup Invoice Generator
    invoice_ready = setup_invoice_app()
    if invoice_ready:
        print("OK Invoice Generator is ready")
    else:
        print("WARNING Invoice Generator may not work properly")
    
    # Create sample data
    create_sample_data()
    
    print("\n" + "=" * 60)
    print("Starting Main Server...")
    print("=" * 60)
    
    try:
        # Start the main server
        subprocess.run([sys.executable, "main_server.py"], cwd=current_dir)
    except KeyboardInterrupt:
        print("\nOK Server stopped by user")
    except Exception as e:
        print(f"ERROR Error starting server: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\nERROR Setup failed. Please check the errors above.")
        sys.exit(1)
    else:
        print("\nOK Setup completed successfully!")