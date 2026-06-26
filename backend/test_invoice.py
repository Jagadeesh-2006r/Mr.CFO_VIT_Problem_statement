import requests
import json

# Test invoice generation
def test_invoice_api():
    # Login first
    login_data = {
        "email": "admin@test.com",
        "password": "admin123"
    }
    
    login_response = requests.post('http://localhost:5001/api/auth/login', json=login_data)
    
    if login_response.status_code == 200:
        token = login_response.json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        
        # Test invoice generation
        invoice_data = {
            "customer_name": "John Doe",
            "customer_phone": "9876543210",
            "payment_method": "Cash",
            "items": [
                {"name": "Cotton Shirt", "quantity": 2, "price": 500.0},
                {"name": "Silk Saree", "quantity": 1, "price": 2000.0}
            ]
        }
        
        response = requests.post('http://localhost:5001/api/invoice/generate', 
                               json=invoice_data, headers=headers)
        
        print("Invoice API Response:", response.json())
    else:
        print("Login failed:", login_response.json())

if __name__ == "__main__":
    test_invoice_api()