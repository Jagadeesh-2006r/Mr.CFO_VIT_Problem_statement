#!/usr/bin/env python3
"""
Test script for AI Revenue Analytics Backend
"""

import sys
import os
import json
import requests
import time
import subprocess
from threading import Thread

def start_backend():
    """Start the backend server in a separate thread"""
    try:
        subprocess.run([sys.executable, "ai_revenue_analytics.py"], cwd=os.getcwd())
    except Exception as e:
        print(f"Error starting backend: {e}")

def test_endpoints():
    """Test all API endpoints"""
    base_url = "http://localhost:5002/api/revenue"
    
    # Wait for server to start
    print("Waiting for server to start...")
    time.sleep(3)
    
    endpoints = [
        "/overview",
        "/materials", 
        "/categories",
        "/timeseries",
        "/performance",
        "/dashboard"
    ]
    
    results = {}
    
    for endpoint in endpoints:
        try:
            print(f"Testing {endpoint}...")
            response = requests.get(f"{base_url}{endpoint}", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                results[endpoint] = {
                    "status": "SUCCESS",
                    "data_keys": list(data.keys()) if isinstance(data, dict) else "Non-dict response"
                }
                print(f"   OK {endpoint} - SUCCESS")
            else:
                results[endpoint] = {
                    "status": f"FAILED - Status {response.status_code}",
                    "error": response.text
                }
                print(f"   FAILED {endpoint} - Status {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            results[endpoint] = {
                "status": "CONNECTION ERROR",
                "error": "Could not connect to server"
            }
            print(f"   ERROR {endpoint} - Connection Error")
        except Exception as e:
            results[endpoint] = {
                "status": "ERROR",
                "error": str(e)
            }
            print(f"   ERROR {endpoint} - Error: {e}")
    
    return results

def test_data_loading():
    """Test if sales data is loaded correctly"""
    print("\nTesting Data Loading...")
    
    # Check if sales.json exists
    if os.path.exists("sales.json"):
        with open("sales.json", 'r') as f:
            sales_data = json.load(f)
        print(f"   Found sales.json with {len(sales_data)} records")
        
        # Show sample data
        if sales_data:
            sample = sales_data[0]
            print(f"   Sample record: {sample.get('category', 'N/A')} - Rs.{sample.get('amount', 0)}")
    else:
        print("   WARNING: sales.json not found - will use sample data")

def run_quick_test():
    """Run a quick test without starting server"""
    print("Quick Backend Test (Import Check)")
    
    try:
        # Test imports
        from ai_revenue_analytics import AIRevenueAnalytics
        print("   Import successful")
        
        # Test class initialization
        analytics = AIRevenueAnalytics()
        print("   Class initialization successful")
        
        # Test data loading
        if analytics.processed_data is not None:
            print(f"   Data loaded: {len(analytics.processed_data)} records")
        else:
            print("   WARNING: No data loaded - using sample data")
        
        # Test basic methods
        overview = analytics.get_revenue_overview()
        if 'error' not in overview:
            print(f"   Revenue overview: Rs.{overview.get('total_revenue', 0):,.2f}")
        else:
            print(f"   ERROR: Revenue overview error: {overview['error']}")
        
        materials = analytics.get_material_analytics()
        if 'error' not in materials:
            print(f"   Material analytics: {len(materials.get('materials', []))} materials")
        else:
            print(f"   ERROR: Material analytics error: {materials['error']}")
        
        return True
        
    except Exception as e:
        print(f"   ERROR: Quick test failed: {e}")
        return False

def main():
    print("AI Revenue Analytics Backend Test Suite")
    print("=" * 50)
    
    # Test data loading
    test_data_loading()
    
    # Quick test
    print("\n" + "=" * 50)
    quick_test_passed = run_quick_test()
    
    if not quick_test_passed:
        print("\nERROR: Quick test failed. Please check the backend code.")
        return
    
    print("\n" + "=" * 50)
    print("Starting Full API Test...")
    
    # Start backend in thread
    backend_thread = Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Test endpoints
    results = test_endpoints()
    
    # Print summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    failed = 0
    
    for endpoint, result in results.items():
        print(f"{endpoint}: {result['status']}")
        if "SUCCESS" in result['status']:
            passed += 1
        else:
            failed += 1
    
    print(f"\nPassed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\nALL TESTS PASSED! Backend is working correctly.")
        print("\nYou can now:")
        print("   1. Open revenue_dashboard.html in your browser")
        print("   2. Access API at http://localhost:5002/api/revenue/dashboard")
    else:
        print(f"\nWARNING: {failed} tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()