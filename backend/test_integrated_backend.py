import requests
import json
import time

def test_backend():
    base_url = 'http://localhost:5001'
    
    print("🧪 Testing MR.CFO Backend...")
    
    # Test status
    try:
        response = requests.get(f'{base_url}/api/status')
        print("✅ Status:", response.json())
    except Exception as e:
        print(f"❌ Status check failed: {e}")
        return
    
    # Test registration
    user_data = {
        "name": "Test Admin",
        "email": "admin@test.com",
        "password": "admin123",
        "role": "admin"
    }
    
    try:
        response = requests.post(f'{base_url}/api/auth/register', json=user_data)
        print("✅ Registration:", response.json())
    except Exception as e:
        print(f"❌ Registration failed: {e}")
    
    # Test login
    login_data = {
        "email": "admin@test.com",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f'{base_url}/api/auth/login', json=login_data)
        if response.status_code == 200:
            token = response.json()['access_token']
            headers = {'Authorization': f'Bearer {token}'}
            print("✅ Login successful")
            
            # Test expense
            expense_data = {
                "description": "Test fabric purchase",
                "amount": 1000,
                "category": "Materials"
            }
            
            response = requests.post(f'{base_url}/api/expenses/advanced', 
                                   json=expense_data, headers=headers)
            print("✅ Add Expense:", response.json())
            
            # Test analytics
            response = requests.get(f'{base_url}/api/analytics/dashboard', headers=headers)
            print("✅ Dashboard:", response.json())
            
        else:
            print("❌ Login failed:", response.json())
    except Exception as e:
        print(f"❌ Login test failed: {e}")

if __name__ == "__main__":
    print("Waiting for backend to start...")
    time.sleep(2)
    test_backend()