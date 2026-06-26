import requests
import json

def test_invoice_generator():
    base_url = 'http://localhost:5555'
    
    print("Testing Standalone Invoice Generator...")
    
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
    
    try:
        response = requests.post(f'{base_url}/generate-invoice', json=invoice_data)
        
        if response.status_code == 200:
            result = response.json()
            print("SUCCESS: Invoice generated!")
            print(f"Invoice ID: {result['invoice_id']}")
            print(f"Total: ₹{result['total']:.2f}")
            
            # Test getting the invoice
            invoice_id = result['invoice_id']
            response = requests.get(f'{base_url}/api/invoice/{invoice_id}')
            
            if response.status_code == 200:
                invoice = response.json()
                print("SUCCESS: Invoice retrieved!")
                print(f"Customer: {invoice['customer_name']}")
                print(f"Items: {len(invoice['items'])}")
            else:
                print("ERROR: Could not retrieve invoice")
                
        else:
            print(f"ERROR: {response.status_code} - {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to invoice generator")
        print("Make sure to run: python standalone_invoice_generator.py")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_invoice_generator()