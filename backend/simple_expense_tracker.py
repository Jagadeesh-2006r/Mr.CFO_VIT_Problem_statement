from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import json
import os
import uuid
from datetime import datetime
from collections import defaultdict

app = Flask(__name__)
CORS(app)
app.config['JWT_SECRET_KEY'] = 'your-secret-key'
jwt = JWTManager(app)

# Local storage
DATA_DIR = 'data'
EXPENSES_FILE = os.path.join(DATA_DIR, 'expenses.json')
BUDGETS_FILE = os.path.join(DATA_DIR, 'budgets.json')

def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def load_expenses():
    ensure_data_dir()
    if os.path.exists(EXPENSES_FILE):
        with open(EXPENSES_FILE, 'r') as f:
            return json.load(f)
    return []

def save_expenses(expenses):
    ensure_data_dir()
    with open(EXPENSES_FILE, 'w') as f:
        json.dump(expenses, f, indent=2, default=str)

def load_budgets():
    ensure_data_dir()
    if os.path.exists(BUDGETS_FILE):
        with open(BUDGETS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_budgets(budgets):
    ensure_data_dir()
    with open(BUDGETS_FILE, 'w') as f:
        json.dump(budgets, f, indent=2, default=str)

@app.route('/api/expenses/advanced', methods=['POST'])
@jwt_required()
def add_advanced_expense():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    expense = {
        'expense_id': str(uuid.uuid4()),
        'user_id': user_id,
        'category': data.get('category', 'General'),
        'description': data.get('description', ''),
        'amount': float(data['amount']),
        'payment_method': data.get('payment_method', 'Cash'),
        'vendor': data.get('vendor', ''),
        'date': data.get('date', datetime.now().strftime('%Y-%m-%d')),
        'created_at': datetime.now().isoformat()
    }
    
    expenses = load_expenses()
    expenses.append(expense)
    save_expenses(expenses)
    
    return jsonify({
        'msg': 'Expense added successfully',
        'expense_id': expense['expense_id']
    }), 201

@app.route('/api/expenses/analytics', methods=['GET'])
@jwt_required()
def expense_analytics():
    user_id = get_jwt_identity()
    expenses = [e for e in load_expenses() if e.get('user_id') == user_id]
    
    if not expenses:
        return jsonify({'msg': 'No expenses found'})
    
    total_expenses = sum(e['amount'] for e in expenses)
    
    # Category breakdown
    categories = defaultdict(float)
    for expense in expenses:
        categories[expense['category']] += expense['amount']
    
    # Monthly trend
    monthly = defaultdict(float)
    for expense in expenses:
        month = expense['date'][:7]
        monthly[month] += expense['amount']
    
    analytics = {
        'total_expenses': total_expenses,
        'expense_count': len(expenses),
        'average_expense': total_expenses / len(expenses),
        'category_breakdown': dict(categories),
        'monthly_trend': dict(monthly)
    }
    
    return jsonify(analytics)

@app.route('/api/expenses/smart-insights', methods=['GET'])
@jwt_required()
def smart_insights():
    user_id = get_jwt_identity()
    expenses = [e for e in load_expenses() if e.get('user_id') == user_id]
    
    insights = {
        'total_expenses': sum(e['amount'] for e in expenses),
        'highest_expense': max(expenses, key=lambda x: x['amount']) if expenses else None,
        'most_frequent_category': max(
            defaultdict(int, {e['category']: sum(1 for ex in expenses if ex['category'] == e['category']) for e in expenses}).items(),
            key=lambda x: x[1]
        )[0] if expenses else None
    }
    
    return jsonify(insights)

@app.route('/api/budgets', methods=['POST'])
@jwt_required()
def create_budget():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    budget = {
        'budget_id': str(uuid.uuid4()),
        'user_id': user_id,
        'category': data['category'],
        'monthly_limit': float(data['monthly_limit']),
        'created_at': datetime.now().isoformat()
    }
    
    budgets = load_budgets()
    budgets.append(budget)
    save_budgets(budgets)
    
    return jsonify({'msg': 'Budget created successfully'}), 201

@app.route('/api/expenses/overview')
def expenses_overview():
    return jsonify({
        'status': 'running',
        'service': 'Simple Expense Tracker',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("Simple Expense Tracker starting on port 5003")
    app.run(debug=True, host='0.0.0.0', port=5003)