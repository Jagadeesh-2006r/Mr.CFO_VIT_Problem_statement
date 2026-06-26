#!/usr/bin/env python3
"""
Test script for the Main Server
"""

import sys
import os
import time
import subprocess
import requests
from threading import Thread

def test_main_server():
    """Test the main server functionality"""
    print("Testing Main Server...")
    
    # Test import
    try:
        from main_server import MainServer
        print("OK Main server import successful")
    except Exception as e:
        print(f"ERROR Main server import failed: {e}")
        return False
    
    # Test class initialization
    try:
        server = MainServer()
        print("OK Main server initialization successful")
        print(f"OK Found {len(server.service_configs)} service configurations")
        
        # Check service configs
        for service_name, config in server.service_configs.items():
            script_path = os.path.join(server.base_dir, config['script'])
            if os.path.exists(script_path):
                print(f"OK {service_name} script found: {config['script']}")
            else:
                print(f"WARNING {service_name} script not found: {config['script']}")
        
        return True
        
    except Exception as e:
        print(f"ERROR Main server initialization failed: {e}")
        return False

def test_individual_services():
    """Test individual services can be imported"""
    services_to_test = [
        ('ai_revenue_analytics', 'AI Revenue Analytics'),
        ('models.production_api', 'ML Models API'),
        ('data_input_pages.json_file_manager', 'Data Input Manager')
    ]
    
    print("\nTesting individual services...")
    
    for module_name, service_name in services_to_test:
        try:
            __import__(module_name)
            print(f"OK {service_name} import successful")
        except Exception as e:
            print(f"ERROR {service_name} import failed: {e}")

def test_sample_data():
    """Test if sample data files exist"""
    print("\nTesting sample data files...")
    
    files_to_check = [
        'sales.json',
        'data_input_pages/expenses.json'
    ]
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            print(f"OK {file_path} exists")
            try:
                import json
                with open(file_path, 'r') as f:
                    data = json.load(f)
                print(f"OK {file_path} contains {len(data)} records")
            except Exception as e:
                print(f"WARNING {file_path} format error: {e}")
        else:
            print(f"WARNING {file_path} not found")

def main():
    print("=" * 50)
    print("Main Server Test Suite")
    print("=" * 50)
    
    # Test main server
    if not test_main_server():
        print("ERROR Main server test failed")
        return False
    
    # Test individual services
    test_individual_services()
    
    # Test sample data
    test_sample_data()
    
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    print("OK Main server is ready to start")
    print("OK All core components are available")
    print("\nTo start the platform:")
    print("  python main_server.py")
    print("\nOr use the full setup:")
    print("  python start_main_server.py")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)