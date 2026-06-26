from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity, create_access_token
import json
import os
import uuid
from datetime import datetime, timedelta
from collections import defaultdict
from security_config import security

app = Flask(__name__)
CORS(app)
app.config['JWT_SECRET_KEY'] = security.JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=8)
jwt = JWTManager(app)

# Local storage
DATA_DIR = 'data'
USERS_FILE = os.path.join(DATA_DIR, 'users.json')
EXPENSES_FILE = os.path.join(DATA_DIR, 'expenses.json')
SALES_FILE = os.path.join(DATA_DIR, 'sales.json')

def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def load_json_file(filename):
    ensure_data_dir()
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            return json.load(f)
    return []

def save_json_file(filename, data):
    ensure_data_dir()
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2, default=str)

# ===================== AUTH ROUTES =====================

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    users = load_json_file(USERS_FILE)
    
    # Check if user exists
    if any(u.get('email') == data['email'] for u in users):
        return jsonify({'msg': 'Email already exists'}), 400
    
    user = {
        'user_id': str(uuid.uuid4()),
        'email': data['email'],
        'name': data['name'],
        'password': security.hash_password(data['password']),
        'role': data.get('role', 'biller'),
        'created_at': datetime.now().isoformat()
    }
    
    users.append(user)
    save_json_file(USERS_FILE, users)
    
    return jsonify({'msg': 'User registered successfully'}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    users = load_json_file(USERS_FILE)
    
    user = next((u for u in users if u.get('email') == data['email']), None)
    
    if not user or not security.verify_password(data['password'], user['password']):
        return jsonify({'msg': 'Invalid credentials'}), 401
    
    access_token = create_access_token(identity=user['user_id'])
    return jsonify({
        'access_token': access_token,
        'role': user['role'],
        'name': user['name']
    })

# ===================== EXPENSE ROUTES =====================

@app.route('/api/expenses/advanced', methods=['POST'])
@jwt_required()
def add_expense():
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
    
    expenses = load_json_file(EXPENSES_FILE)
    expenses.append(expense)
    save_json_file(EXPENSES_FILE, expenses)
    
    return jsonify({'msg': 'Expense added successfully'}), 201

@app.route('/api/expenses', methods=['GET'])
@jwt_required()
def get_expenses():
    user_id = get_jwt_identity()
    expenses = load_json_file(EXPENSES_FILE)
    user_expenses = [e for e in expenses if e.get('user_id') == user_id]
    return jsonify(user_expenses)

@app.route('/api/expenses/analytics', methods=['GET'])
@jwt_required()
def expense_analytics():
    user_id = get_jwt_identity()
    expenses = [e for e in load_json_file(EXPENSES_FILE) if e.get('user_id') == user_id]
    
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

# ===================== SALES ROUTES =====================

@app.route('/api/sales', methods=['POST'])
@jwt_required()
def add_sale():
    data = request.get_json()
    user_id = get_jwt_identity()
    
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
    
    sales = load_json_file(SALES_FILE)
    sales.append(sale)
    save_json_file(SALES_FILE, sales)
    
    return jsonify({'msg': 'Sale added successfully'}), 201

@app.route('/api/sales', methods=['GET'])
@jwt_required()
def get_sales():
    user_id = get_jwt_identity()
    sales = load_json_file(SALES_FILE)
    user_sales = [s for s in sales if s.get('user_id') == user_id]
    return jsonify(user_sales)

# ===================== ANALYTICS ROUTES =====================

@app.route('/api/analytics/dashboard', methods=['GET'])
@jwt_required()
def dashboard():
    user_id = get_jwt_identity()
    expenses = [e for e in load_json_file(EXPENSES_FILE) if e.get('user_id') == user_id]
    sales = [s for s in load_json_file(SALES_FILE) if s.get('user_id') == user_id]
    
    total_expenses = sum(e['amount'] for e in expenses)
    total_income = sum(s['total_amount'] for s in sales)
    
    return jsonify({
        'total_income': total_income,
        'total_expenses': total_expenses,
        'profit': total_income - total_expenses,
        'total_transactions': len(sales),
        'expense_count': len(expenses)
    })

# ===================== INVOICE ROUTES =====================

@app.route('/api/invoice/generate', methods=['POST'])
@jwt_required()
def generate_invoice():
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
        'total': total,
        'message': 'Invoice generated successfully'
    })

# ===================== STATUS ROUTES =====================

@app.route('/api/status')
def status():
    return jsonify({
        'status': 'running',
        'service': 'Integrated MR.CFO Backend',
        'timestamp': datetime.now().isoformat(),
        'features': ['auth', 'expenses', 'sales', 'analytics', 'invoices']
    })

if __name__ == '__main__':
    print("Integrated MR.CFO Backend starting on port 5001")
    app.run(debug=True, host='0.0.0.0', port=5001)