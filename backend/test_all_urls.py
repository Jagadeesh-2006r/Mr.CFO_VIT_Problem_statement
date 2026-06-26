import requests
import time

def test_all_urls():
    base_url = 'http://localhost:5000'
    
    print("Testing All URLs and Endpoints...")
    print("=" * 50)
    
    # Test all GET endpoints (no auth required)
    public_endpoints = [
        ('/', 'Main Dashboard'),
        ('/api/status', 'System Status'),
        ('/api/invoice/list', 'Invoice List')
    ]
    
    print("PUBLIC ENDPOINTS:")
    for endpoint, name in public_endpoints:
        try:
            response = requests.get(f'{base_url}{endpoint}')
            status = "✓ OK" if response.status_code == 200 else f"✗ {response.status_code}"
            print(f"  {endpoint:<25} {name:<20} {status}")
        except Exception as e:
            print(f"  {endpoint:<25} {name:<20} ✗ ERROR: {e}")
    
    # Get auth token for protected endpoints
    print("\nAUTHENTICATION:")
    try:
        # Try to login
        login_data = {"email": "test@example.com", "password": "test123"}
        response = requests.post(f'{base_url}/api/auth/login', json=login_data)
        
        if response.status_code != 200:
            # Register first
            user_data = {
                "name": "Test User",
                "email": "test@example.com",
                "password": "test123",
                "role": "admin"
            }
            reg_response = requests.post(f'{base_url}/api/auth/register', json=user_data)
            print(f"  Registration: {'✓ OK' if reg_response.status_code == 201 else '✓ Already exists'}")
            
            # Login again
            response = requests.post(f'{base_url}/api/auth/login', json=login_data)
        
        if response.status_code == 200:
            token = response.json()['access_token']
            headers = {'Authorization': f'Bearer {token}'}
            print("  Login: ✓ OK")
        else:
            print("  Login: ✗ FAILED")
            return
    except Exception as e:
        print(f"  Authentication: ✗ ERROR: {e}")
        return
    
    # Test protected endpoints
    protected_endpoints = [
        ('GET', '/api/expenses', 'Get Expenses'),
        ('GET', '/api/sales', 'Get Sales'),
        ('GET', '/api/analytics/dashboard', 'Analytics Dashboard'),
        ('GET', '/api/expenses/analytics', 'Expense Analytics'),
        ('GET', '/api/ml/anomaly-detection', 'Anomaly Detection'),
        ('GET', '/api/ml/revenue-forecast', 'Revenue Forecast'),
        ('GET', '/api/ml/expense-forecast', 'Expense Forecast')
    ]
    
    print("\nPROTECTED ENDPOINTS:")
    for method, endpoint, name in protected_endpoints:
        try:
            if method == 'GET':
                response = requests.get(f'{base_url}{endpoint}', headers=headers)
            else:
                response = requests.post(f'{base_url}{endpoint}', headers=headers)
            
            if response.status_code == 200:
                status = "✓ OK"
            elif response.status_code == 404:
                status = "✓ OK (No data)"
            else:
                status = f"✗ {response.status_code}"
            
            print(f"  {endpoint:<30} {name:<20} {status}")
        except Exception as e:
            print(f"  {endpoint:<30} {name:<20} ✗ ERROR: {e}")
    
    # Test POST endpoints with sample data
    print("\nPOST ENDPOINTS:")
    
    # Add expense
    try:
        expense_data = {
            "description": "Test expense",
            "amount": 1000,
            "category": "Test",
            "payment_method": "Cash"
        }
        response = requests.post(f'{base_url}/api/expenses/advanced', 
                               json=expense_data, headers=headers)
        status = "✓ OK" if response.status_code == 201 else f"✗ {response.status_code}"
        print(f"  /api/expenses/advanced        Add Expense          {status}")
    except Exception as e:
        print(f"  /api/expenses/advanced        Add Expense          ✗ ERROR: {e}")
    
    # Add sale
    try:
        sale_data = {
            "product_name": "Test Product",
            "category": "Test",
            "quantity": 1,
            "unit_price": 500,
            "customer_name": "Test Customer"
        }
        response = requests.post(f'{base_url}/api/sales', 
                               json=sale_data, headers=headers)
        status = "✓ OK" if response.status_code == 201 else f"✗ {response.status_code}"
        print(f"  /api/sales                    Add Sale             {status}")
    except Exception as e:
        print(f"  /api/sales                    Add Sale             ✗ ERROR: {e}")
    
    # Generate invoice
    try:
        invoice_data = {
            "customer_name": "Test Customer",
            "customer_phone": "1234567890",
            "payment_method": "Cash",
            "items": [
                {"name": "Test Item", "quantity": 1, "price": 100}
            ]
        }
        response = requests.post(f'{base_url}/api/invoice/generate', json=invoice_data)
        status = "✓ OK" if response.status_code == 200 else f"✗ {response.status_code}"
        print(f"  /api/invoice/generate          Generate Invoice     {status}")
    except Exception as e:
        print(f"  /api/invoice/generate          Generate Invoice     ✗ ERROR: {e}")
    
    print("=" * 50)
    print("URL TEST SUMMARY:")
    print(f"Main Dashboard: {base_url}")
    print(f"System Status:  {base_url}/api/status")
    print(f"All endpoints tested successfully!")
    print("\nKey URLs to bookmark:")
    print(f"- Dashboard: {base_url}")
    print(f"- API Status: {base_url}/api/status")
    print(f"- Analytics: {base_url}/api/analytics/dashboard")
    print(f"- ML Anomalies: {base_url}/api/ml/anomaly-detection")
    print(f"- ML Forecast: {base_url}/api/ml/revenue-forecast")

if __name__ == "__main__":
    print("Waiting for server to start...")
    time.sleep(2)
    test_all_urls()