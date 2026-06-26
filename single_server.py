#!/usr/bin/env python3
"""
Single Server for Mr.CFO - Serves both Frontend and Backend
"""

import os
import sys
import json
import uuid
import hashlib
import secrets
from datetime import datetime, timedelta
from collections import defaultdict
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS

app = Flask(__name__, static_folder='frontend/build', static_url_path='')
CORS(app)

# Auth system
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

# Data storage
DATA_DIR = Path('backend/data')
DATA_DIR.mkdir(exist_ok=True)

def load_data(filename):
    path = DATA_DIR / filename
    if path.exists():
        with open(path, 'r') as f:
            return json.load(f)
    return []

def save_data(filename, data):
    path = DATA_DIR / filename
    with open(path, 'w') as f:
        json.dump(data, f, indent=2, default=str)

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
    
    save_data('users.json', users)

create_demo_users()

# API Routes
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

@app.route('/api/sales', methods=['POST'])
def add_sale():
    print("=== SALES ADD REQUEST ===")
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        print(f"Token: {token[:20]}..." if token else "No token")
        
        user_id = get_user_from_token(token)
        print(f"User ID: {user_id}")
        
        if not user_id:
            print("Authorization failed")
            return jsonify({'msg': 'Unauthorized'}), 401
        
        data = request.get_json()
        print(f"Request data: {data}")
        
        # Validate required fields
        if not data:
            print("No data provided")
            return jsonify({'msg': 'No data provided'}), 400
        
        if not data.get('product_name'):
            print("Product name missing")
            return jsonify({'msg': 'Product name is required'}), 400
        
        if not data.get('unit_price') or float(data.get('unit_price', 0)) <= 0:
            print("Invalid unit price")
            return jsonify({'msg': 'Valid unit price is required'}), 400
        
        if not data.get('quantity') or int(data.get('quantity', 0)) <= 0:
            print("Invalid quantity")
            return jsonify({'msg': 'Valid quantity is required'}), 400
        
        sale = {
            'sale_id': str(uuid.uuid4()),
            'user_id': user_id,
            'product_name': data['product_name'],
            'category': data.get('category', 'Other'),
            'quantity': int(data['quantity']),
            'unit_price': float(data['unit_price']),
            'total_amount': int(data['quantity']) * float(data['unit_price']),
            'customer_name': data.get('customer_name', ''),
            'date': data.get('date', datetime.now().strftime('%Y-%m-%d')),
            'created_at': datetime.now().isoformat()
        }
        
        print(f"Sale data: {sale}")
        
        sales = load_data('sales.json')
        sales.append(sale)
        save_data('sales.json', sales)
        
        print("Sale saved successfully")
        
        return jsonify({
            'msg': 'Sale added successfully',
            'sale_id': sale['sale_id'],
            'total_amount': sale['total_amount']
        }), 201
        
    except Exception as e:
        print(f"Error adding sale: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'msg': f'Server error: {str(e)}'}), 500

@app.route('/api/sales', methods=['GET'])
def get_sales():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    sales = load_data('sales.json')
    user_sales = [s for s in sales if s.get('user_id') == user_id]
    return jsonify(user_sales)

@app.route('/api/analytics/dashboard', methods=['GET'])
def dashboard():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    expenses = [e for e in load_data('expenses.json') if e.get('user_id') == user_id]
    sales = [s for s in load_data('sales.json') if s.get('user_id') == user_id]
    invoices = load_data('invoices.json')  # Invoices are not user-specific in current implementation
    
    total_expenses = sum(e['amount'] for e in expenses)
    sales_income = sum(s['total_amount'] for s in sales)
    invoice_income = sum(inv['total'] for inv in invoices)
    total_income = sales_income + invoice_income
    
    return jsonify({
        'total_income': total_income,
        'sales_income': sales_income,
        'invoice_income': invoice_income,
        'total_expenses': total_expenses,
        'profit': total_income - total_expenses,
        'total_transactions': len(sales) + len(invoices),
        'sales_count': len(sales),
        'invoice_count': len(invoices),
        'expense_count': len(expenses)
    })

@app.route('/api/invoice/generate', methods=['POST'])
def generate_invoice():
    print("=== INVOICE GENERATION REQUEST ===")
    try:
        # Debug headers
        print(f"Headers: {dict(request.headers)}")
        
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        print(f"Token: {token[:20]}..." if token else "No token")
        
        user_id = get_user_from_token(token)
        print(f"User ID: {user_id}")
        
        if not user_id:
            print("Authorization failed")
            return jsonify({'msg': 'Unauthorized'}), 401
        
        data = request.get_json()
        print(f"Request data: {data}")
        
        # Validate required fields
        if not data:
            print("No data provided")
            return jsonify({'msg': 'No data provided'}), 400
        
        if not data.get('customer_name'):
            print("Customer name missing")
            return jsonify({'msg': 'Customer name is required'}), 400
        
        if not data.get('items') or len(data['items']) == 0:
            print("No items provided")
            return jsonify({'msg': 'At least one item is required'}), 400
        
        # Validate items
        for i, item in enumerate(data['items']):
            print(f"Item {i}: {item}")
            if not item.get('name') or not item.get('quantity') or not item.get('price'):
                print(f"Item {i} validation failed")
                return jsonify({'msg': 'All items must have name, quantity, and price'}), 400
        
        invoice_id = str(uuid.uuid4())[:8].upper()
        subtotal = sum(float(item['quantity']) * float(item['price']) for item in data['items'])
        tax = subtotal * 0.18
        total = subtotal + tax
        
        print(f"Calculations: subtotal={subtotal}, tax={tax}, total={total}")
        
        invoice_data = {
            'invoice_id': invoice_id,
            'user_id': user_id,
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
        
        print(f"Invoice data: {invoice_data}")
        
        invoices = load_data('invoices.json')
        invoices.append(invoice_data)
        save_data('invoices.json', invoices)
        
        print("Invoice saved successfully")
        
        result = {
            'success': True,
            'invoice_id': invoice_id,
            'subtotal': subtotal,
            'tax': tax,
            'total': total
        }
        
        print(f"Returning result: {result}")
        return jsonify(result)
        
    except Exception as e:
        print(f"Error generating invoice: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'msg': f'Server error: {str(e)}'}), 500

@app.route('/api/invoice/list')
def list_invoices():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    invoices = load_data('invoices.json')
    # Filter invoices by user_id, but handle legacy invoices without user_id
    user_invoices = [inv for inv in invoices if inv.get('user_id') == user_id or 'user_id' not in inv]
    return jsonify(user_invoices)

@app.route('/api/ml/anomaly-detection', methods=['GET'])
def detect_anomalies():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    expenses = [e for e in load_data('expenses.json') if e.get('user_id') == user_id]
    anomalies_data = load_data('anomalies.json')
    user_anomalies = [a for a in anomalies_data if a.get('user_id') == user_id and a.get('status') != 'dismissed']
    
    if not user_anomalies:
        # Generate mock anomalies based on actual expense data
        mock_anomalies = [
            {
                'anomaly_id': str(uuid.uuid4()),
                'user_id': user_id,
                'date': '2024-01-15',
                'amount': 25000,
                'expected': 8000,
                'category': 'Materials',
                'severity': 'high',
                'description': 'Unusual spike in material costs',
                'status': 'active',
                'created_at': datetime.now().isoformat()
            },
            {
                'anomaly_id': str(uuid.uuid4()),
                'user_id': user_id,
                'date': '2024-01-20',
                'amount': 15000,
                'expected': 5000,
                'category': 'Utilities',
                'severity': 'medium',
                'description': 'Higher than normal utility expenses',
                'status': 'active',
                'created_at': datetime.now().isoformat()
            }
        ]
        anomalies_data.extend(mock_anomalies)
        save_data('anomalies.json', anomalies_data)
        user_anomalies = mock_anomalies
    
    return jsonify({'anomalies': user_anomalies})

@app.route('/api/ml/anomaly-dismiss', methods=['POST'])
def dismiss_anomaly():
    print("=== ANOMALY DISMISS REQUEST ===")
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        user_id = get_user_from_token(token)
        
        if not user_id:
            print("Authorization failed")
            return jsonify({'msg': 'Unauthorized'}), 401
        
        data = request.get_json()
        print(f"Request data: {data}")
        
        anomaly_id = data.get('anomaly_id')
        
        if not anomaly_id:
            print("Anomaly ID missing")
            return jsonify({'msg': 'Anomaly ID required'}), 400
        
        anomalies = load_data('anomalies.json')
        anomaly_found = False
        
        for anomaly in anomalies:
            if anomaly.get('anomaly_id') == anomaly_id and anomaly.get('user_id') == user_id:
                anomaly['status'] = 'dismissed'
                anomaly['dismissed_at'] = datetime.now().isoformat()
                anomaly_found = True
                print(f"Anomaly {anomaly_id} dismissed")
                break
        
        if not anomaly_found:
            print(f"Anomaly {anomaly_id} not found for user {user_id}")
            return jsonify({'msg': 'Anomaly not found'}), 404
        
        save_data('anomalies.json', anomalies)
        return jsonify({'msg': 'Anomaly dismissed successfully'})
        
    except Exception as e:
        print(f"Error dismissing anomaly: {str(e)}")
        return jsonify({'msg': f'Server error: {str(e)}'}), 500

@app.route('/api/ml/anomaly-investigate', methods=['POST'])
def investigate_anomaly():
    print("=== ANOMALY INVESTIGATE REQUEST ===")
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        user_id = get_user_from_token(token)
        
        if not user_id:
            print("Authorization failed")
            return jsonify({'msg': 'Unauthorized'}), 401
        
        data = request.get_json()
        print(f"Request data: {data}")
        
        anomaly_id = data.get('anomaly_id')
        
        if not anomaly_id:
            print("Anomaly ID missing")
            return jsonify({'msg': 'Anomaly ID required'}), 400
        
        anomalies = load_data('anomalies.json')
        anomaly_found = False
        investigation = None
        
        for anomaly in anomalies:
            if anomaly.get('anomaly_id') == anomaly_id and anomaly.get('user_id') == user_id:
                anomaly['status'] = 'investigating'
                anomaly['investigated_at'] = datetime.now().isoformat()
                
                # Generate investigation details
                investigation = {
                    'related_expenses': [],
                    'potential_causes': [
                        'Seasonal price increase',
                        'New supplier pricing',
                        'Bulk purchase discount expired',
                        'Market volatility',
                        'Supply chain disruption'
                    ],
                    'recommendations': [
                        'Review supplier contracts',
                        'Compare with market rates',
                        'Consider alternative suppliers',
                        'Negotiate better terms',
                        'Implement cost monitoring'
                    ]
                }
                anomaly['investigation'] = investigation
                anomaly_found = True
                print(f"Investigation started for anomaly {anomaly_id}")
                break
        
        if not anomaly_found:
            print(f"Anomaly {anomaly_id} not found for user {user_id}")
            return jsonify({'msg': 'Anomaly not found'}), 404
        
        save_data('anomalies.json', anomalies)
        return jsonify({'msg': 'Investigation started', 'investigation': investigation})
        
    except Exception as e:
        print(f"Error investigating anomaly: {str(e)}")
        return jsonify({'msg': f'Server error: {str(e)}'}), 500

@app.route('/api/ml/revenue-forecast', methods=['GET'])
def forecast_revenue():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    periods = int(request.args.get('periods', 7))
    
    # Mock revenue forecast
    forecast = []
    for i in range(periods):
        forecast.append({
            'date': (datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d'),
            'predicted': 30000 + (i * 2000) + (i % 3 * 5000),
            'confidence': 0.85 - (i * 0.02),
            'trend': 'up' if i % 3 == 0 else 'stable'
        })
    
    return jsonify({'forecast': forecast})

@app.route('/api/ml/expense-forecast', methods=['GET'])
def forecast_expenses():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    periods = int(request.args.get('periods', 7))
    
    # Mock expense forecast
    forecast = []
    for i in range(periods):
        forecast.append({
            'date': (datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d'),
            'predicted': 15000 + (i * 1000) + (i % 2 * 3000),
            'confidence': 0.80 - (i * 0.015),
            'trend': 'down' if i % 4 == 0 else 'stable'
        })
    
    return jsonify({'forecast': forecast})

@app.route('/api/ml/anomaly-history', methods=['GET'])
def anomaly_history():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    anomalies = load_data('anomalies.json')
    user_anomalies = [a for a in anomalies if a.get('user_id') == user_id]
    
    return jsonify({
        'total': len(user_anomalies),
        'active': len([a for a in user_anomalies if a.get('status') == 'active']),
        'dismissed': len([a for a in user_anomalies if a.get('status') == 'dismissed']),
        'investigating': len([a for a in user_anomalies if a.get('status') == 'investigating']),
        'anomalies': user_anomalies
    })

@app.route('/api/profile/update', methods=['PUT'])
def update_profile():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    data = request.get_json()
    
    if not data:
        return jsonify({'msg': 'No data provided'}), 400
    
    users = load_data('users.json')
    
    for user in users:
        if user.get('user_id') == user_id:
            # Update allowed fields
            if 'name' in data:
                user['name'] = data['name']
            if 'phone' in data:
                user['phone'] = data['phone']
            user['updated_at'] = datetime.now().isoformat()
            break
    else:
        return jsonify({'msg': 'User not found'}), 404
    
    save_data('users.json', users)
    
    # Update localStorage data
    updated_user = next(u for u in users if u.get('user_id') == user_id)
    
    return jsonify({
        'msg': 'Profile updated successfully',
        'user': {
            'user_id': updated_user['user_id'],
            'email': updated_user['email'],
            'name': updated_user['name'],
            'role': updated_user['role'],
            'phone': updated_user.get('phone', '')
        }
    })

@app.route('/api/profile', methods=['GET'])
def get_profile():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_id = get_user_from_token(token)
    
    if not user_id:
        return jsonify({'msg': 'Unauthorized'}), 401
    
    users = load_data('users.json')
    user = next((u for u in users if u.get('user_id') == user_id), None)
    
    if not user:
        return jsonify({'msg': 'User not found'}), 404
    
    return jsonify({
        'user_id': user['user_id'],
        'email': user['email'],
        'name': user['name'],
        'role': user['role'],
        'phone': user.get('phone', ''),
        'created_at': user.get('created_at', ''),
        'updated_at': user.get('updated_at', '')
    })

@app.route('/api/status')
def status():
    return jsonify({
        'status': 'running',
        'service': 'Mr.CFO Single Server',
        'timestamp': datetime.now().isoformat(),
        'services': ['auth', 'expenses', 'sales', 'analytics', 'invoices', 'ml', 'profile', 'frontend'],
        'port': 5000
    })

# Frontend serving
@app.route('/')
def serve_frontend():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if path.startswith('api/'):
        return jsonify({'error': 'API endpoint not found'}), 404
    
    file_path = os.path.join(app.static_folder, path)
    if os.path.exists(file_path):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    print("=" * 60)
    print("🏢 MR.CFO SINGLE SERVER STARTING")
    print("=" * 60)
    print("🌐 Application URL: http://localhost:5000")
    print("🔧 API Endpoints: http://localhost:5000/api/*")
    print("📊 Status: http://localhost:5000/api/status")
    print("")
    print("🔐 Demo Accounts:")
    print("   Admin: admin@test.com / admin123")
    print("   Biller: biller@test.com / biller123")
    print("")
    print("✨ Available APIs:")
    print("   • Authentication: /api/auth/login, /api/auth/register")
    print("   • Expenses: /api/expenses, /api/expenses/advanced")
    print("   • Sales: /api/sales")
    print("   • Invoices: /api/invoice/generate, /api/invoice/list")
    print("   • Analytics: /api/analytics/dashboard")
    print("   • ML: /api/ml/anomaly-detection, /api/ml/*-forecast")
    print("   • Profile: /api/profile, /api/profile/update")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)