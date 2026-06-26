import requests
import json
import time

def test_ml_endpoints():
    base_url = 'http://localhost:5000'
    
    print("Testing ML Endpoints...")
    print("=" * 40)
    
    # First login to get token
    login_data = {"email": "test@example.com", "password": "test123"}
    
    try:
        response = requests.post(f'{base_url}/api/auth/login', json=login_data)
        if response.status_code == 200:
            token = response.json()['access_token']
            headers = {'Authorization': f'Bearer {token}'}
            print("✓ Login successful")
        else:
            print("✗ Login failed - creating test user first")
            # Register test user
            user_data = {
                "name": "Test User",
                "email": "test@example.com", 
                "password": "test123",
                "role": "admin"
            }
            requests.post(f'{base_url}/api/auth/register', json=user_data)
            
            # Try login again
            response = requests.post(f'{base_url}/api/auth/login', json=login_data)
            token = response.json()['access_token']
            headers = {'Authorization': f'Bearer {token}'}
            print("✓ User created and logged in")
    except Exception as e:
        print(f"✗ Authentication failed: {e}")
        return
    
    # Add some test data first
    print("\nAdding test data...")
    
    # Add expenses
    test_expenses = [
        {"description": "Normal expense", "amount": 1000, "category": "Materials"},
        {"description": "Regular expense", "amount": 1200, "category": "Materials"},
        {"description": "Huge expense", "amount": 15000, "category": "Equipment"},  # Anomaly
        {"description": "Small expense", "amount": 50, "category": "Office"},      # Anomaly
        {"description": "Normal expense", "amount": 1100, "category": "Materials"}
    ]
    
    for expense in test_expenses:
        requests.post(f'{base_url}/api/expenses/advanced', json=expense, headers=headers)
    
    # Add sales
    test_sales = [
        {"product_name": "Shirt", "category": "Clothing", "quantity": 2, "unit_price": 800, "customer_name": "John"},
        {"product_name": "Saree", "category": "Clothing", "quantity": 1, "unit_price": 3000, "customer_name": "Jane"},
        {"product_name": "Blouse", "category": "Clothing", "quantity": 3, "unit_price": 500, "customer_name": "Bob"}
    ]
    
    for sale in test_sales:
        requests.post(f'{base_url}/api/sales', json=sale, headers=headers)
    
    print("✓ Test data added")
    
    # Test ML endpoints
    print("\nTesting ML Endpoints:")
    
    # Test 1: Anomaly Detection
    try:
        response = requests.get(f'{base_url}/api/ml/anomaly-detection', headers=headers)
        if response.status_code == 200:
            anomalies = response.json()
            print("✓ Anomaly Detection: OK")
            print(f"  - Total records: {anomalies['total_records']}")
            print(f"  - Anomalies found: {anomalies['anomaly_count']}")
            print(f"  - Anomaly rate: {anomalies['anomaly_rate']:.1f}%")
            
            if anomalies['anomalies']:
                print("  - Sample anomaly:", anomalies['anomalies'][0]['description'])
        else:
            print("✗ Anomaly Detection: Failed")
            print(f"  Response: {response.text}")
    except Exception as e:
        print(f"✗ Anomaly Detection: Error - {e}")
    
    # Test 2: Revenue Forecast
    try:
        response = requests.get(f'{base_url}/api/ml/revenue-forecast?periods=5', headers=headers)
        if response.status_code == 200:
            forecast = response.json()
            print("✓ Revenue Forecast: OK")
            print(f"  - Trend: {forecast['trend']}")
            print(f"  - Trend rate: {forecast['trend_rate']}%")
            print(f"  - Next 5 days forecast: {len(forecast['forecast'])} predictions")
            
            if forecast['forecast']:
                next_day = forecast['forecast'][0]
                print(f"  - Tomorrow's prediction: ₹{next_day['predicted_amount']}")
        else:
            print("✗ Revenue Forecast: Failed")
            print(f"  Response: {response.text}")
    except Exception as e:
        print(f"✗ Revenue Forecast: Error - {e}")
    
    # Test 3: Expense Forecast
    try:
        response = requests.get(f'{base_url}/api/ml/expense-forecast?periods=3', headers=headers)
        if response.status_code == 200:
            forecast = response.json()
            print("✓ Expense Forecast: OK")
            print(f"  - Trend: {forecast['trend']}")
            print(f"  - Base amount: ₹{forecast['base_amount']}")
            print(f"  - Next 3 days forecast: {len(forecast['forecast'])} predictions")
        else:
            print("✗ Expense Forecast: Failed")
            print(f"  Response: {response.text}")
    except Exception as e:
        print(f"✗ Expense Forecast: Error - {e}")
    
    print("=" * 40)
    print("ML Endpoints Test Complete!")
    print("\nAvailable ML URLs:")
    print(f"- Anomaly Detection: {base_url}/api/ml/anomaly-detection")
    print(f"- Revenue Forecast: {base_url}/api/ml/revenue-forecast?periods=7")
    print(f"- Expense Forecast: {base_url}/api/ml/expense-forecast?periods=7")

if __name__ == "__main__":
    print("Waiting for server to start...")
    time.sleep(2)
    test_ml_endpoints()