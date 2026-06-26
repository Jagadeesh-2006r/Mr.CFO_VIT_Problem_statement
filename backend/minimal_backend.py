from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import uuid
import hashlib
import secrets
from datetime import datetime
from collections import defaultdict

app = Flask(__name__)
CORS(app)

# Simple auth without JWT
active_sessions = {}

def hash_password(password):
    salt = secrets.token_hex(16)
    return salt + ':' + hashlib.sha256((salt + password).encode()).hexdigest()

def verify_password(password, hashed):
    salt, hash_part = hashed.split(':')
    return hashlib.sha256((salt + password).encode()).hexdigest() == hash_part

def create_session(user_id):
    token = secrets.token_urlsafe(32)
    active_sessions[token] = user_id
    return token

def get_user_from_token(token):
    return active_sessions.get(token)

# Storage
DATA_DIR = 'data'
os.makedirs(DATA_DIR, exist_ok=True)

def load_data(filename):
    path = os.path.join(DATA_DIR, filename)
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return []

def save_data(filename, data):
    path = os.path.join(DATA_DIR, filename)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2, default=str)

# Auth routes
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    users = load_data('users.json')
    
    if any(u.get('email') == data['email'] for u in users):
        return jsonify({'msg': 'Email already exists'}), 400
    
    user = {
        'user_id': str(uuid.uuid4()),
        'email': data['email'],
        'name': data['name'],
        'password': hash_password(data['password']),
        'role': data.get('role', 'biller'),
        'created_at': datetime.now().isoformat()
    }
    
    users.append(user)
    save_data('users.json', users)
    return jsonify({'msg': 'User registered successfully'}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    users = load_data('users.json')
    
    user = next((u for u in users if u.get('email') == data['email']), None)
    
    if not user or not verify_password(data['password'], user['password']):
        return jsonify({'msg': 'Invalid credentials'}), 401
    
    token = create_session(user['user_id'])
    return jsonify({
        'access_token': token,
        'role': user['role'],
        'name': user['name']
    })

# Expense routes
@app.route('/api/expenses/advanced', methods=['POST'])
def add_expense():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    data = request.get_json()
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
    
    expenses = load_data('expenses.json')
    expenses.append(expense)
    save_data('expenses.json', expenses)
    
    return jsonify({'msg': 'Expense added successfully'}), 201

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    expenses = load_data('expenses.json')
    user_expenses = [e for e in expenses if e.get('user_id') == user_id]
    return jsonify(user_expenses)

@app.route('/api/expenses/analytics', methods=['GET'])
def expense_analytics():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    expenses = [e for e in load_data('expenses.json') if e.get('user_id') == user_id]
    
    if not expenses:
        return jsonify({'msg': 'No expenses found'})
    
    total = sum(e['amount'] for e in expenses)
    categories = defaultdict(float)
    monthly = defaultdict(float)
    
    for expense in expenses:
        categories[expense['category']] += expense['amount']
        monthly[expense['date'][:7]] += expense['amount']
    
    return jsonify({
        'total_expenses': total,
        'expense_count': len(expenses),
        'category_breakdown': dict(categories),
        'monthly_trend': dict(monthly)
    })

# Sales routes
@app.route('/api/sales', methods=['POST'])
def add_sale():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    data = request.get_json()
    sale = {
        'sale_id': str(uuid.uuid4()),
        'user_id': user_id,
        'product_name': data['product_name'],
        'category': data['category'],
        'quantity': int(data['quantity']),
        'unit_price': float(data['unit_price']),
        'total_amount': int(data['quantity']) * float(data['unit_price']),
        'customer_name': data.get('customer_name', ''),
        'date': data.get('date', datetime.now().strftime('%Y-%m-%d')),
        'created_at': datetime.now().isoformat()
    }
    
    sales = load_data('sales.json')
    sales.append(sale)
    save_data('sales.json', sales)
    
    return jsonify({'msg': 'Sale added successfully'}), 201

@app.route('/api/sales', methods=['GET'])
def get_sales():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    sales = load_data('sales.json')
    user_sales = [s for s in sales if s.get('user_id') == user_id]
    return jsonify(user_sales)

# Analytics
@app.route('/api/analytics/dashboard', methods=['GET'])
def dashboard():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    expenses = [e for e in load_data('expenses.json') if e.get('user_id') == user_id]
    sales = [s for s in load_data('sales.json') if s.get('user_id') == user_id]
    
    total_expenses = sum(e['amount'] for e in expenses)
    total_income = sum(s['total_amount'] for s in sales)
    
    return jsonify({
        'total_income': total_income,
        'total_expenses': total_expenses,
        'profit': total_income - total_expenses,
        'total_transactions': len(sales),
        'expense_count': len(expenses)
    })

# Invoice
@app.route('/api/invoice/generate', methods=['POST'])
def generate_invoice():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    data = request.get_json()
    invoice_id = str(uuid.uuid4())[:8]
    subtotal = sum(item['quantity'] * item['price'] for item in data['items'])
    tax = subtotal * 0.18
    total = subtotal + tax
    
    return jsonify({
        'success': True,
        'invoice_id': invoice_id,
        'subtotal': subtotal,
        'tax': tax,
        'total': total
    })

@app.route('/api/status')
def status():
    return jsonify({
        'status': 'running',
        'service': 'Minimal MR.CFO Backend',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("Minimal MR.CFO Backend starting on port 5001")
    app.run(debug=True, host='0.0.0.0', port=5001)