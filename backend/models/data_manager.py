import json
import pandas as pd
from datetime import datetime

def add_sale_record(sale_data):
    """Add new sale record to sales.json"""
    try:
        with open("sales.json", "r") as f:
            sales = json.load(f)
    except FileNotFoundError:
        sales = []
    
    # Add timestamp if not provided
    if 'date' not in sale_data:
        sale_data['date'] = datetime.now().isoformat()
    
    sales.append(sale_data)
    
    with open("sales.json", "w") as f:
        json.dump(sales, f, indent=2)
    
    return {"status": "success", "message": "Sale record added"}

def add_purchase_record(purchase_data):
    """Add new purchase record to purchases.json"""
    try:
        with open("purchases.json", "r") as f:
            purchases = json.load(f)
    except FileNotFoundError:
        purchases = []
    
    # Add timestamp if not provided
    if 'date' not in purchase_data:
        purchase_data['date'] = datetime.now().isoformat()
    
    purchases.append(purchase_data)
    
    with open("purchases.json", "w") as f:
        json.dump(purchases, f, indent=2)
    
    return {"status": "success", "message": "Purchase record added"}

def get_current_data():
    """Get current sales and purchases data"""
    try:
        with open("sales.json", "r") as f:
            sales = json.load(f)
        with open("purchases.json", "r") as f:
            purchases = json.load(f)
        return {"sales": sales, "purchases": purchases}
    except FileNotFoundError:
        return {"sales": [], "purchases": []}

def clear_data():
    """Clear all data (for testing)"""
    with open("sales.json", "w") as f:
        json.dump([], f)
    with open("purchases.json", "w") as f:
        json.dump([], f)
    return {"status": "success", "message": "Data cleared"}