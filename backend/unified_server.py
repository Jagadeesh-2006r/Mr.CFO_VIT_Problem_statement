from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import json
import os
import uuid
import hashlib
import secrets
from datetime import datetime
from collections import defaultdict
import threading
import time
try:
    from ml_models import anomaly_detector, forecaster
except ImportError:
    anomaly_detector = None
    forecaster = None
try:
    from web_pages import LOGIN_PAGE, REGISTER_PAGE, EXPENSE_PAGE, INVOICE_PAGE
    from additional_pages import SALES_PAGE, DASHBOARD_PAGE, API_DOCS_PAGE
except ImportError:
    LOGIN_PAGE = REGISTER_PAGE = EXPENSE_PAGE = INVOICE_PAGE = "<h1>Page not found</h1>"
    SALES_PAGE = DASHBOARD_PAGE = API_DOCS_PAGE = "<h1>Page not found</h1>"

app = Flask(__name__)
CORS(app, origins=['http://localhost:3000'], supports_credentials=True)

# Simple auth
active_sessions = {}

# Create demo users if not exist
def create_demo_users():
    users = load_data('users.json')
    demo_users = [
        {
            'user_id': 'admin-demo-001',
            'email': 'admin@test.com',
            'name': 'Admin User',
            'password': hash_password('admin123'),
            'role': 'admin',
            'created_at': datetime.now().isoformat()
        },
        {
            'user_id': 'biller-demo-001',
            'email': 'biller@test.com',
            'name': 'Biller User',
            'password': hash_password('biller123'),
            'role': 'biller',
            'created_at': datetime.now().isoformat()
        }
    ]
    
    for demo_user in demo_users:
        if not any(u.get('email') == demo_user['email'] for u in users):
            users.append(demo_user)
            print(f"Created demo user: {demo_user['email']}")
    
    save_data('users.json', users)

# Initialize demo users
create_demo_users()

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

# ===================== MAIN DASHBOARD =====================

MAIN_DASHBOARD = '''
<!DOCTYPE html>
<html>
<head>
    <title>MR.CFO - Unified Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; }
        .header { background: #007bff; color: white; padding: 1rem; text-align: center; }
        .container { max-width: 1200px; margin: 2rem auto; padding: 0 1rem; }
        .services { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 2rem; }
        .service-card { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .service-card h3 { color: #007bff; margin-bottom: 1rem; }
        .service-card p { margin-bottom: 1rem; color: #666; }
        .btn { display: inline-block; padding: 0.75rem 1.5rem; background: #007bff; color: white; text-decoration: none; border-radius: 4px; margin: 0.5rem 0.5rem 0.5rem 0; }
        .btn:hover { background: #0056b3; }
        .status { margin: 2rem 0; padding: 1rem; background: white; border-radius: 8px; }
        .status-item { display: inline-block; margin: 0.5rem; padding: 0.5rem 1rem; background: #28a745; color: white; border-radius: 4px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>MR.CFO - Complete Business Management System</h1>
        <p>All services running on unified server - Port 5000</p>
    </div>
    
    <div class="container">
        <div class="status">
            <h3>System Status</h3>
            <div class="status-item">Authentication Service</div>
            <div class="status-item">Expense Tracker</div>
            <div class="status-item">Sales Management</div>
            <div class="status-item">Invoice Generator</div>
            <div class="status-item">Analytics Dashboard</div>
        </div>
        
        <div class="services">
            <div class="service-card">
                <h3>Authentication</h3>
                <p>User registration and login system with role-based access (Admin/Biller)</p>
                <a href="/login" class="btn">Login</a>
                <a href="/register" class="btn">Register</a>
            </div>
            
            <div class="service-card">
                <h3>Expense Management</h3>
                <p>Advanced expense tracking with categories, analytics, and budget management</p>
                <a href="/expenses" class="btn">Manage Expenses</a>
                <a href="/expense-analytics" class="btn">View Analytics</a>
            </div>
            
            <div class="service-card">
                <h3>Sales Management</h3>
                <p>Track sales, manage inventory, and monitor revenue performance</p>
                <a href="/sales" class="btn">Manage Sales</a>
                <a href="/sales-data" class="btn">View Sales Data</a>
            </div>
            
            <div class="service-card">
                <h3>Invoice Generator</h3>
                <p>Generate professional PDF invoices with automatic calculations</p>
                <a href="/invoice" class="btn">Create Invoice</a>
                <a href="/invoice-list" class="btn">View Invoices</a>
            </div>
            
            <div class="service-card">
                <h3>Analytics Dashboard</h3>
                <p>Business intelligence with charts, trends, and performance metrics</p>
                <a href="/dashboard" class="btn">View Dashboard</a>
                <a href="/analytics" class="btn">Full Analytics</a>
            </div>
            
            <div class="service-card">
                <h3>ML Analytics</h3>
                <p>AI-powered anomaly detection and forecasting models</p>
                <a href="/ml-anomalies" class="btn">Anomaly Detection</a>
                <a href="/ml-forecast" class="btn">Revenue Forecast</a>
                <a href="/ml-expenses" class="btn">Expense Forecast</a>
            </div>
            
            <div class="service-card">
                <h3>API Documentation</h3>
                <p>RESTful API endpoints for all services</p>
                <a href="/api/status" class="btn">System Status</a>
                <a href="/api-docs" class="btn">API Docs</a>
            </div>
        </div>
    </div>
</body>
</html>
'''

# ===================== AUTH ROUTES =====================

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not all(k in data for k in ['email', 'password', 'name']):
        return jsonify({'msg': 'Missing required fields'}), 400
    
    users = load_data('users.json')
    
    if any(u.get('email') == data['email'] for u in users):
        return jsonify({'msg': 'Email already exists'}), 400
    
    user = {
        'user_id': str(uuid.uuid4()),
        'email': data['email'],
        'name': data['name'],
        'password': hash_password(data['password']),
        'role': data.get('role', 'admin'),
        'created_at': datetime.now().isoformat()
    }
    
    users.append(user)
    save_data('users.json', users)
    return jsonify({
        'msg': 'User registered successfully',
        'user': {
            'user_id': user['user_id'],
            'email': user['email'],
            'name': user['name'],
            'role': user['role']
        }
    }), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not all(k in data for k in ['email', 'password']):
        return jsonify({'msg': 'Email and password required'}), 400
    
    users = load_data('users.json')
    
    user = next((u for u in users if u.get('email') == data['email']), None)
    
    if not user or not verify_password(data['password'], user['password']):
        return jsonify({'msg': 'Invalid email or password'}), 401
    
    token = create_session(user['user_id'])
    return jsonify({
        'access_token': token,
        'role': user['role'],
        'name': user['name'],
        'user_id': user['user_id'],
        'email': user['email']
    })

# ===================== EXPENSE ROUTES =====================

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

# ===================== SALES ROUTES =====================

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

# ===================== ANALYTICS ROUTES =====================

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

@app.route('/api/ml/anomaly-detection', methods=['GET'])
def detect_anomalies():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    expenses = [e for e in load_data('expenses.json') if e.get('user_id') == user_id]
    
    if not expenses:
        return jsonify({'msg': 'No expense data available'}), 404
    
    if anomaly_detector:
        anomalies = anomaly_detector.detect_anomalies(expenses)
        return jsonify(anomalies)
    else:
        return jsonify({'msg': 'ML service not available', 'anomalies': []})

@app.route('/api/ml/revenue-forecast', methods=['GET'])
def forecast_revenue():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    sales = [s for s in load_data('sales.json') if s.get('user_id') == user_id]
    periods = int(request.args.get('periods', 7))
    
    if not sales:
        return jsonify({'msg': 'No sales data available'}), 404
    
    if forecaster:
        forecast = forecaster.forecast_revenue(sales, periods)
        return jsonify(forecast)
    else:
        return jsonify({'msg': 'ML service not available', 'forecast': []})

@app.route('/api/ml/expense-forecast', methods=['GET'])
def forecast_expenses():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    expenses = [e for e in load_data('expenses.json') if e.get('user_id') == user_id]
    periods = int(request.args.get('periods', 7))
    
    if not expenses:
        return jsonify({'msg': 'No expense data available'}), 404
    
    if forecaster:
        forecast = forecaster.forecast_expenses(expenses, periods)
        return jsonify(forecast)
    else:
        return jsonify({'msg': 'ML service not available', 'forecast': []})

# ===================== INVOICE ROUTES =====================

@app.route('/api/invoice/generate', methods=['POST'])
def generate_invoice():
    data = request.get_json()
    
    invoice_id = str(uuid.uuid4())[:8].upper()
    subtotal = sum(item['quantity'] * item['price'] for item in data['items'])
    tax = subtotal * 0.18
    total = subtotal + tax
    
    invoice_data = {
        'invoice_id': invoice_id,
        'customer_name': data['customer_name'],
        'customer_phone': data.get('customer_phone', ''),
        'payment_method': data.get('payment_method', 'Cash'),
        'items': data['items'],
        'subtotal': subtotal,
        'tax': tax,
        'total': total,
        'date': datetime.now().strftime('%Y-%m-%d'),
        'generated_at': datetime.now().isoformat()
    }
    
    invoices = load_data('invoices.json')
    invoices.append(invoice_data)
    save_data('invoices.json', invoices)
    
    return jsonify({
        'success': True,
        'invoice_id': invoice_id,
        'subtotal': subtotal,
        'tax': tax,
        'total': total
    })

@app.route('/api/invoice/list')
def list_invoices():
    invoices = load_data('invoices.json')
    return jsonify(invoices)

# ===================== MAIN ROUTES =====================

@app.route('/')
def main_dashboard():
    return render_template_string(MAIN_DASHBOARD)

@app.route('/login')
def login_page():
    return render_template_string(LOGIN_PAGE)

@app.route('/register')
def register_page():
    return render_template_string(REGISTER_PAGE)

@app.route('/expenses')
def expenses_page():
    return render_template_string(EXPENSE_PAGE)

@app.route('/invoice')
def invoice_page():
    return render_template_string(INVOICE_PAGE)

@app.route('/sales')
def sales_page():
    return render_template_string(SALES_PAGE)

@app.route('/dashboard')
def dashboard_page():
    return render_template_string(DASHBOARD_PAGE)

@app.route('/expense-analytics')
def expense_analytics_page():
    return jsonify({'redirect': '/api/expenses/analytics'})

@app.route('/sales-data')
def sales_data_page():
    return jsonify({'redirect': '/api/sales'})

@app.route('/invoice-list')
def invoice_list_page():
    return jsonify({'redirect': '/api/invoice/list'})

@app.route('/analytics')
def analytics_page():
    return jsonify({'redirect': '/api/analytics/dashboard'})

@app.route('/ml-anomalies')
def ml_anomalies_page():
    return jsonify({'redirect': '/api/ml/anomaly-detection'})

@app.route('/ml-forecast')
def ml_forecast_page():
    return jsonify({'redirect': '/api/ml/revenue-forecast'})

@app.route('/ml-expenses')
def ml_expenses_page():
    return jsonify({'redirect': '/api/ml/expense-forecast'})

@app.route('/api-docs')
def api_docs_page():
    return render_template_string(API_DOCS_PAGE)

@app.route('/api/status')
def status():
    return jsonify({
        'status': 'running',
        'service': 'Unified MR.CFO Server',
        'timestamp': datetime.now().isoformat(),
        'services': ['auth', 'expenses', 'sales', 'analytics', 'invoices', 'ml'],
        'port': 5000
    })

if __name__ == '__main__':
    print("=" * 50)
    print("MR.CFO UNIFIED SERVER STARTING")
    print("=" * 50)
    print("Main Dashboard: http://localhost:5000")
    print("Frontend URL: http://localhost:3000")
    print("API Status: http://localhost:5000/api/status")
    print("")
    print("Demo Accounts:")
    print("- Admin: admin@test.com / admin123")
    print("- Biller: biller@test.com / biller123")
    print("")
    print("Available Services:")
    print("- Authentication: /api/auth/*")
    print("- Expenses: /api/expenses/*")
    print("- Sales: /api/sales/*")
    print("- Analytics: /api/analytics/*")
    print("- Invoices: /api/invoice/*")
    print("- ML Services: /api/ml/*")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)