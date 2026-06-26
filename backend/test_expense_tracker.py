import requests
import json

def test_expense_tracker():
    base_url = 'http://localhost:5003'
    
    # Test health check
    try:
        response = requests.get(f'{base_url}/api/expenses/overview')
        print("Health Check:", response.json())
    except Exception as e:
        print(f"Health check failed: {e}")
    
    # Test with sample data (no auth required for testing)
    sample_expense = {
        "description": "Cotton fabric purchase",
        "amount": 5000,
        "category": "Materials",
        "payment_method": "Cash",
        "vendor": "ABC Textiles"
    }
    
    try:
        # This will fail without auth, but we can see if the endpoint exists
        response = requests.post(f'{base_url}/api/expenses/advanced', json=sample_expense)
        print("Add Expense Response:", response.status_code, response.text[:200])
    except Exception as e:
        print(f"Add expense test failed: {e}")

if __name__ == "__main__":
    test_expense_tracker()