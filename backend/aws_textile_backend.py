import boto3
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import json
from datetime import datetime, timedelta
from decimal import Decimal
import uuid
import os
from auth_routes import auth_bp
from user_management import user_bp
from invoice_api import invoice_bp
from security_config import security
from data_encryption import DataEncryption
import logging

app = Flask(__name__)
CORS(app)

# AWS Configuration with enhanced security
app.config['JWT_SECRET_KEY'] = security.JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=8)
app.config['JWT_ALGORITHM'] = 'HS256'
jwt = JWTManager(app)

# Security headers
@app.after_request
def after_request(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(invoice_bp, url_prefix='/api/invoice')

# AWS Services
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
s3 = boto3.client('s3', region_name='us-east-1')

# DynamoDB Tables
users_table = dynamodb.Table('textile_users')
expenses_table = dynamodb.Table('textile_expenses')
sales_table = dynamodb.Table('textile_sales')
inventory_table = dynamodb.Table('textile_inventory')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, obj).default(obj)

# Auth routes moved to auth_routes.py blueprint

# ===================== EXPENSE ROUTES =====================

@app.route('/api/expenses', methods=['POST'])
@jwt_required()
def add_expense():
    data = request.get_json()
    
    expense = {
        'expense_id': str(uuid.uuid4()),
        'user_id': get_jwt_identity(),
        'category': data['category'],
        'description': security.encrypt_data(data.get('description', '')),
        'amount': Decimal(str(data['amount'])),
        'payment_method': data.get('payment_method', 'Cash'),
        'receipt_url': security.encrypt_data(data.get('receipt_url', '')),
        'date': data.get('date', datetime.now().strftime('%Y-%m-%d')),
        'created_at': datetime.now().isoformat()
    }
    
    expenses_table.put_item(Item=expense)
    return jsonify({'msg': 'Expense added successfully'}), 201

@app.route('/api/expenses', methods=['GET'])
@jwt_required()
def get_expenses():
    try:
        response = expenses_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': get_jwt_identity()}
        )
        
        expenses = response['Items']
        # Decrypt sensitive data for response
        decrypted_expenses = []
        for expense in expenses:
            decrypted = expense.copy()
            if 'description' in decrypted:
                decrypted['description'] = security.decrypt_data(decrypted['description'])
            if 'receipt_url' in decrypted:
                decrypted['receipt_url'] = security.decrypt_data(decrypted['receipt_url'])
            decrypted_expenses.append(decrypted)
        return json.dumps(decrypted_expenses, cls=DecimalEncoder)
    except Exception as e:
        return jsonify({'msg': 'Error fetching expenses'}), 500

@app.route('/api/expenses/<expense_id>', methods=['PUT'])
@jwt_required()
def update_expense(expense_id):
    data = request.get_json()
    
    try:
        expenses_table.update_item(
            Key={'expense_id': expense_id},
            UpdateExpression='SET category = :cat, description = :desc, amount = :amt, payment_method = :pm',
            ExpressionAttributeValues={
                ':cat': data.get('category'),
                ':desc': data.get('description'),
                ':amt': Decimal(str(data.get('amount'))),
                ':pm': data.get('payment_method')
            },
            ConditionExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': get_jwt_identity()}
        )
        return jsonify({'msg': 'Expense updated successfully'})
    except Exception as e:
        return jsonify({'msg': 'Error updating expense'}), 500

@app.route('/api/expenses/<expense_id>', methods=['DELETE'])
@jwt_required()
def delete_expense(expense_id):
    try:
        expenses_table.delete_item(
            Key={'expense_id': expense_id},
            ConditionExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': get_jwt_identity()}
        )
        return jsonify({'msg': 'Expense deleted successfully'})
    except Exception as e:
        return jsonify({'msg': 'Error deleting expense'}), 500

# ===================== SALES ROUTES =====================

@app.route('/api/sales', methods=['POST'])
@jwt_required()
def add_sale():
    data = request.get_json()
    
    sale = {
        'sale_id': str(uuid.uuid4()),
        'user_id': get_jwt_identity(),
        'product_name': data['product_name'],
        'category': data['category'],
        'quantity': int(data['quantity']),
        'unit_price': Decimal(str(data['unit_price'])),
        'total_amount': Decimal(str(data['quantity'])) * Decimal(str(data['unit_price'])),
        'customer_name': security.encrypt_data(data.get('customer_name', '')),
        'payment_method': data.get('payment_method', 'Cash'),
        'date': data.get('date', datetime.now().strftime('%Y-%m-%d')),
        'created_at': datetime.now().isoformat()
    }
    
    sales_table.put_item(Item=sale)
    return jsonify({'msg': 'Sale added successfully'}), 201

@app.route('/api/sales', methods=['GET'])
@jwt_required()
def get_sales():
    try:
        response = sales_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': get_jwt_identity()}
        )
        
        sales = response['Items']
        # Decrypt sensitive data for response
        decrypted_sales = []
        for sale in sales:
            decrypted = sale.copy()
            if 'customer_name' in decrypted:
                decrypted['customer_name'] = security.decrypt_data(decrypted['customer_name'])
            decrypted_sales.append(decrypted)
        return json.dumps(decrypted_sales, cls=DecimalEncoder)
    except Exception as e:
        return jsonify({'msg': 'Error fetching sales'}), 500

# ===================== ANALYTICS ROUTES =====================

@app.route('/api/analytics/expense-chart', methods=['GET'])
@jwt_required()
def expense_chart():
    try:
        response = expenses_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': get_jwt_identity()}
        )
        
        expenses = response['Items']
        
        # Group by category
        category_totals = {}
        monthly_data = {}
        
        for expense in expenses:
            category = expense['category']
            amount = float(expense['amount'])
            date = expense['date']
            month = date[:7]  # YYYY-MM
            
            # Category pie chart data
            if category in category_totals:
                category_totals[category] += amount
            else:
                category_totals[category] = amount
            
            # Monthly line chart data
            if month in monthly_data:
                monthly_data[month] += amount
            else:
                monthly_data[month] = amount
        
        return jsonify({
            'pie_chart': {
                'labels': list(category_totals.keys()),
                'data': list(category_totals.values())
            },
            'line_chart': {
                'labels': sorted(monthly_data.keys()),
                'data': [monthly_data[month] for month in sorted(monthly_data.keys())]
            }
        })
    except Exception as e:
        return jsonify({'msg': 'Error generating expense chart'}), 500

@app.route('/api/analytics/income-chart', methods=['GET'])
@jwt_required()
def income_chart():
    try:
        response = sales_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': get_jwt_identity()}
        )
        
        sales = response['Items']
        
        # Group by category and month
        category_totals = {}
        monthly_data = {}
        
        for sale in sales:
            category = sale['category']
            amount = float(sale['total_amount'])
            date = sale['date']
            month = date[:7]  # YYYY-MM
            
            # Category pie chart data
            if category in category_totals:
                category_totals[category] += amount
            else:
                category_totals[category] = amount
            
            # Monthly line chart data
            if month in monthly_data:
                monthly_data[month] += amount
            else:
                monthly_data[month] = amount
        
        return jsonify({
            'pie_chart': {
                'labels': list(category_totals.keys()),
                'data': list(category_totals.values())
            },
            'line_chart': {
                'labels': sorted(monthly_data.keys()),
                'data': [monthly_data[month] for month in sorted(monthly_data.keys())]
            }
        })
    except Exception as e:
        return jsonify({'msg': 'Error generating income chart'}), 500

@app.route('/api/analytics/dashboard', methods=['GET'])
@jwt_required()
def dashboard():
    try:
        user_id = get_jwt_identity()
        
        # Get expenses
        expense_response = expenses_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id}
        )
        
        # Get sales
        sales_response = sales_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id}
        )
        
        expenses = expense_response['Items']
        sales = sales_response['Items']
        
        # Calculate totals
        total_expenses = sum(float(e['amount']) for e in expenses)
        total_income = sum(float(s['total_amount']) for s in sales)
        profit = total_income - total_expenses
        
        # Monthly trends
        current_month = datetime.now().strftime('%Y-%m')
        monthly_expenses = sum(float(e['amount']) for e in expenses if e['date'].startswith(current_month))
        monthly_income = sum(float(s['total_amount']) for s in sales if s['date'].startswith(current_month))
        
        return jsonify({
            'total_income': total_income,
            'total_expenses': total_expenses,
            'profit': profit,
            'monthly_income': monthly_income,
            'monthly_expenses': monthly_expenses,
            'monthly_profit': monthly_income - monthly_expenses,
            'total_transactions': len(sales),
            'expense_categories': len(set(e['category'] for e in expenses))
        })
    except Exception as e:
        return jsonify({'msg': 'Error generating dashboard'}), 500

# ===================== INVENTORY ROUTES =====================

@app.route('/api/inventory', methods=['POST'])
@jwt_required()
def add_inventory():
    data = request.get_json()
    
    item = {
        'item_id': str(uuid.uuid4()),
        'user_id': get_jwt_identity(),
        'product_name': data['product_name'],
        'category': data['category'],
        'quantity': int(data['quantity']),
        'unit_price': Decimal(str(data['unit_price'])),
        'supplier': data.get('supplier', ''),
        'date_added': datetime.now().strftime('%Y-%m-%d'),
        'created_at': datetime.now().isoformat()
    }
    
    inventory_table.put_item(Item=item)
    return jsonify({'msg': 'Inventory item added successfully'}), 201

@app.route('/api/inventory', methods=['GET'])
@jwt_required()
def get_inventory():
    try:
        response = inventory_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': get_jwt_identity()}
        )
        
        inventory = response['Items']
        return json.dumps(inventory, cls=DecimalEncoder)
    except Exception as e:
        return jsonify({'msg': 'Error fetching inventory'}), 500

@app.route('/api/textile/status')
def textile_status():
    """Get textile backend status for health check"""
    return jsonify({
        'status': 'running',
        'service': 'AWS Textile Backend',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5001))
    print(f"AWS Textile Backend starting on port {port}")
    app.run(debug=False, host='0.0.0.0', port=port)