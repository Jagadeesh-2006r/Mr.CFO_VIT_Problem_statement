import json
import os
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# File paths
EXPENSES_FILE = 'expenses.json'
INCOME_FILE = 'sales.json'  # Using sales.json for ML model compatibility

class JSONFileManager:
    """Manage JSON files for expense and income data"""
    
    @staticmethod
    def load_expenses():
        """Load expenses from JSON file"""
        try:
            with open(EXPENSES_FILE, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    @staticmethod
    def save_expenses(expenses):
        """Save expenses to JSON file"""
        with open(EXPENSES_FILE, 'w') as f:
            json.dump(expenses, f, indent=2)
    
    @staticmethod
    def load_income():
        """Load income/sales from JSON file"""
        try:
            with open(INCOME_FILE, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    @staticmethod
    def save_income(income):
        """Save income/sales to JSON file"""
        with open(INCOME_FILE, 'w') as f:
            json.dump(income, f, indent=2)
    
    @staticmethod
    def add_expense(expense_data):
        """Add new expense record"""
        expenses = JSONFileManager.load_expenses()
        
        # Add metadata
        expense_data['id'] = str(len(expenses) + 1)
        expense_data['created_at'] = datetime.now().isoformat()
        
        expenses.append(expense_data)
        JSONFileManager.save_expenses(expenses)
        return expense_data
    
    @staticmethod
    def add_income(income_data):
        """Add new income record"""
        income = JSONFileManager.load_income()
        
        # Convert to ML model format
        ml_format = {
            'date': income_data['date'],
            'amount': income_data['amount'],
            'product_category': income_data['product_category'],
            'quantity': income_data.get('quantity', 1),
            'customer_name': income_data.get('customer_name', ''),
            'payment_method': income_data.get('payment_method', 'Cash'),
            'created_at': datetime.now().isoformat()
        }
        
        income.append(ml_format)
        JSONFileManager.save_income(income)
        return ml_format

# API Endpoints
@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """Get all expenses"""
    expenses = JSONFileManager.load_expenses()
    return jsonify(expenses)

@app.route('/api/expenses', methods=['POST'])
def add_expense():
    """Add new expense"""
    data = request.get_json()
    expense = JSONFileManager.add_expense(data)
    return jsonify({'message': 'Expense added successfully', 'expense': expense}), 201

@app.route('/api/income', methods=['GET'])
def get_income():
    """Get all income records"""
    income = JSONFileManager.load_income()
    return jsonify(income)

@app.route('/api/income', methods=['POST'])
def add_income():
    """Add new income record"""
    data = request.get_json()
    income = JSONFileManager.add_income(data)
    return jsonify({'message': 'Income added successfully', 'income': income}), 201

@app.route('/api/analytics/summary', methods=['GET'])
def get_analytics_summary():
    """Get analytics summary"""
    expenses = JSONFileManager.load_expenses()
    income = JSONFileManager.load_income()
    
    total_expenses = sum(float(e.get('amount', 0)) for e in expenses)
    total_income = sum(float(i.get('amount', 0)) for i in income)
    net_profit = total_income - total_expenses
    profit_margin = (net_profit / total_income * 100) if total_income > 0 else 0
    
    # Category breakdown
    expense_categories = {}
    for expense in expenses:
        category = expense.get('category', 'Other')
        expense_categories[category] = expense_categories.get(category, 0) + float(expense.get('amount', 0))
    
    income_categories = {}
    for item in income:
        category = item.get('product_category', 'Other')
        income_categories[category] = income_categories.get(category, 0) + float(item.get('amount', 0))
    
    return jsonify({
        'summary': {
            'total_income': total_income,
            'total_expenses': total_expenses,
            'net_profit': net_profit,
            'profit_margin': profit_margin
        },
        'expense_categories': expense_categories,
        'income_categories': income_categories,
        'transaction_count': {
            'expenses': len(expenses),
            'income': len(income)
        }
    })

@app.route('/api/ml/prepare-data', methods=['POST'])
def prepare_ml_data():
    """Prepare data for ML models"""
    expenses = JSONFileManager.load_expenses()
    income = JSONFileManager.load_income()
    
    # Convert expenses to purchases format for ML
    purchases = []
    for expense in expenses:
        purchase = {
            'date': expense['date'],
            'amount': expense['amount'],
            'product_category': expense.get('category', 'General'),
            'quantity': 1,
            'created_at': expense.get('created_at', datetime.now().isoformat())
        }
        purchases.append(purchase)
    
    # Save in ML model format
    with open('../textile_cfo_ml/sales.json', 'w') as f:
        json.dump(income, f, indent=2)
    
    with open('../textile_cfo_ml/purchases.json', 'w') as f:
        json.dump(purchases, f, indent=2)
    
    return jsonify({
        'message': 'Data prepared for ML models',
        'sales_records': len(income),
        'purchase_records': len(purchases)
    })

@app.route('/api/export/all', methods=['GET'])
def export_all_data():
    """Export all data as JSON"""
    expenses = JSONFileManager.load_expenses()
    income = JSONFileManager.load_income()
    
    export_data = {
        'exported_at': datetime.now().isoformat(),
        'expenses': expenses,
        'income': income,
        'summary': {
            'total_expenses': sum(float(e.get('amount', 0)) for e in expenses),
            'total_income': sum(float(i.get('amount', 0)) for i in income),
            'expense_count': len(expenses),
            'income_count': len(income)
        }
    }
    
    filename = f"textile_business_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    with open(filename, 'w') as f:
        json.dump(export_data, f, indent=2)
    
    return send_from_directory('.', filename, as_attachment=True)

@app.route('/')
def index():
    """Serve the main dashboard"""
    return send_from_directory('.', 'expense_tracker_dashboard.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory('.', filename)

@app.route('/api/data/status')
def data_status():
    """Get data manager status for health check"""
    return jsonify({
        'status': 'running',
        'service': 'Data Input Manager',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5006))
    print(f"Starting JSON File Manager Server on port {port}")
    print(f"Dashboard: http://localhost:{port}")
    print(f"Expense Input: http://localhost:{port}/expense_input.html")
    print(f"Income Input: http://localhost:{port}/income_input.html")
    print(f"Analytics: http://localhost:{port}/api/analytics/summary")
    
    app.run(debug=False, host='0.0.0.0', port=port)