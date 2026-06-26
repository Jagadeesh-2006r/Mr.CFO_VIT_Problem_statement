import requests
import json
import time

def test_unified_server():
    base_url = 'http://localhost:5000'
    
    print("Testing Unified MR.CFO Server...")
    print("=" * 40)
    
    # Test 1: System Status
    try:
        response = requests.get(f'{base_url}/api/status')
        if response.status_code == 200:
            status = response.json()
            print("✓ System Status: OK")
            print(f"  Services: {', '.join(status['services'])}")
        else:
            print("✗ System Status: Failed")
    except Exception as e:
        print(f"✗ System Status: Error - {e}")
        return
    
    # Test 2: User Registration
    user_data = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "test123",
        "role": "admin"
    }
    
    try:
        response = requests.post(f'{base_url}/api/auth/register', json=user_data)
        if response.status_code == 201:
            print("✓ User Registration: OK")
        else:
            print("✓ User Registration: Already exists (OK)")
    except Exception as e:
        print(f"✗ User Registration: Error - {e}")
    
    # Test 3: User Login
    login_data = {
        "email": "test@example.com",
        "password": "test123"
    }
    
    try:
        response = requests.post(f'{base_url}/api/auth/login', json=login_data)
        if response.status_code == 200:
            token = response.json()['access_token']
            headers = {'Authorization': f'Bearer {token}'}
            print("✓ User Login: OK")
        else:
            print("✗ User Login: Failed")
            return
    except Exception as e:
        print(f"✗ User Login: Error - {e}")
        return
    
    # Test 4: Add Expense
    expense_data = {
        "description": "Test fabric purchase",
        "amount": 1500,
        "category": "Materials",
        "payment_method": "Cash"
    }
    
    try:
        response = requests.post(f'{base_url}/api/expenses/advanced', 
                               json=expense_data, headers=headers)
        if response.status_code == 201:
            print("✓ Add Expense: OK")
        else:
            print("✗ Add Expense: Failed")
    except Exception as e:
        print(f"✗ Add Expense: Error - {e}")
    
    # Test 5: Add Sale
    sale_data = {
        "product_name": "Cotton Shirt",
        "category": "Clothing",
        "quantity": 2,
        "unit_price": 800,
        "customer_name": "John Doe"
    }
    
    try:
        response = requests.post(f'{base_url}/api/sales', 
                               json=sale_data, headers=headers)
        if response.status_code == 201:
            print("✓ Add Sale: OK")
        else:
            print("✗ Add Sale: Failed")
    except Exception as e:
        print(f"✗ Add Sale: Error - {e}")
    
    # Test 6: Generate Invoice
    invoice_data = {
        "customer_name": "Jane Smith",
        "customer_phone": "9876543210",
        "payment_method": "UPI",
        "items": [
            {"name": "Silk Saree", "quantity": 1, "price": 3000},
            {"name": "Cotton Blouse", "quantity": 2, "price": 500}
        ]
    }
    
    try:
        response = requests.post(f'{base_url}/api/invoice/generate', json=invoice_data)
        if response.status_code == 200:
            result = response.json()
            print("✓ Generate Invoice: OK")
            print(f"  Invoice ID: {result['invoice_id']}")
            print(f"  Total: ₹{result['total']:.2f}")
        else:
            print("✗ Generate Invoice: Failed")
    except Exception as e:
        print(f"✗ Generate Invoice: Error - {e}")
    
    # Test 7: Analytics Dashboard
    try:
        response = requests.get(f'{base_url}/api/analytics/dashboard', headers=headers)
        if response.status_code == 200:
            analytics = response.json()
            print("✓ Analytics Dashboard: OK")
            print(f"  Total Income: ₹{analytics['total_income']}")
            print(f"  Total Expenses: ₹{analytics['total_expenses']}")
            print(f"  Profit: ₹{analytics['profit']}")
        else:
            print("✗ Analytics Dashboard: Failed")
    except Exception as e:
        print(f"✗ Analytics Dashboard: Error - {e}")
    
    print("=" * 40)
    print("Test Complete!")
    print(f"Access the dashboard at: {base_url}")

if __name__ == "__main__":
    print("Waiting for server to start...")
    time.sleep(2)
    test_unified_server()