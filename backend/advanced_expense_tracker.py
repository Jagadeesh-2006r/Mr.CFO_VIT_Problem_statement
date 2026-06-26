import boto3
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import json
from datetime import datetime, timedelta
from decimal import Decimal
import uuid
from collections import defaultdict
import os
try:
    import numpy as np
except ImportError:
    np = None

app = Flask(__name__)
CORS(app)
app.config['JWT_SECRET_KEY'] = 'your-secret-key'
jwt = JWTManager(app)

# AWS Services - with fallback to local storage
try:
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    expenses_table = dynamodb.Table('textile_expenses')
    budgets_table = dynamodb.Table('textile_budgets')
except Exception as e:
    print(f"AWS connection failed, using local storage: {e}")
    dynamodb = None
    expenses_table = None
    budgets_table = None

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, obj).default(obj)

# ===================== ADVANCED EXPENSE MANAGEMENT =====================

@app.route('/api/expenses/advanced', methods=['POST'])
@jwt_required()
def add_advanced_expense():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    # Auto-categorization based on description
    category = auto_categorize_expense(data.get('description', ''), data.get('amount', 0))
    
    expense = {
        'expense_id': str(uuid.uuid4()),
        'user_id': user_id,
        'category': data.get('category', category),
        'subcategory': data.get('subcategory', ''),
        'description': data['description'],
        'amount': Decimal(str(data['amount'])),
        'payment_method': data.get('payment_method', 'Cash'),
        'vendor': data.get('vendor', ''),
        'receipt_url': data.get('receipt_url', ''),
        'tax_amount': Decimal(str(data.get('tax_amount', 0))),
        'is_recurring': data.get('is_recurring', False),
        'recurring_frequency': data.get('recurring_frequency', ''),
        'project_id': data.get('project_id', ''),
        'location': data.get('location', ''),
        'approval_status': 'pending' if data.get('amount', 0) > 10000 else 'approved',
        'tags': data.get('tags', []),
        'date': data.get('date', datetime.now().strftime('%Y-%m-%d')),
        'created_at': datetime.now().isoformat(),
        'month_year': datetime.now().strftime('%Y-%m')
    }
    
    # Check budget limits
    budget_alert = check_budget_limits(user_id, expense['category'], float(expense['amount']))
    
    if expenses_table:
        expenses_table.put_item(Item=expense)
    else:
        # Fallback to local file storage
        save_expense_locally(expense)
    
    return jsonify({
        'msg': 'Advanced expense added successfully',
        'expense_id': expense['expense_id'],
        'auto_category': category,
        'budget_alert': budget_alert
    }), 201

@app.route('/api/expenses/analytics', methods=['GET'])
@jwt_required()
def expense_analytics():
    user_id = get_jwt_identity()
    period = request.args.get('period', 'month')  # month, quarter, year
    
    # Get expenses for the period
    expenses = get_expenses_by_period(user_id, period)
    
    analytics = {
        'total_expenses': sum(float(e['amount']) for e in expenses),
        'expense_count': len(expenses),
        'average_expense': sum(float(e['amount']) for e in expenses) / len(expenses) if expenses else 0,
        'category_breakdown': get_category_breakdown(expenses),
        'monthly_trend': get_monthly_trend(user_id),
        'top_vendors': get_top_vendors(expenses),
        'payment_method_distribution': get_payment_method_distribution(expenses),
        'budget_utilization': get_budget_utilization(user_id),
        'expense_patterns': analyze_expense_patterns(expenses),
        'cost_optimization': get_cost_optimization_suggestions(expenses),
        'tax_summary': get_tax_summary(expenses)
    }
    
    return json.dumps(analytics, cls=DecimalEncoder)

@app.route('/api/expenses/smart-insights', methods=['GET'])
@jwt_required()
def smart_insights():
    user_id = get_jwt_identity()
    expenses = get_all_user_expenses(user_id)
    
    insights = {
        'spending_anomalies': detect_spending_anomalies(expenses),
        'seasonal_patterns': detect_seasonal_patterns(expenses),
        'vendor_analysis': analyze_vendor_performance(expenses),
        'cost_saving_opportunities': identify_cost_savings(expenses),
        'budget_recommendations': generate_budget_recommendations(expenses),
        'expense_forecasting': forecast_future_expenses(expenses),
        'efficiency_metrics': calculate_efficiency_metrics(expenses)
    }
    
    return json.dumps(insights, cls=DecimalEncoder)

@app.route('/api/budgets', methods=['POST'])
@jwt_required()
def create_budget():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    budget = {
        'budget_id': str(uuid.uuid4()),
        'user_id': user_id,
        'category': data['category'],
        'monthly_limit': Decimal(str(data['monthly_limit'])),
        'quarterly_limit': Decimal(str(data.get('quarterly_limit', data['monthly_limit'] * 3))),
        'yearly_limit': Decimal(str(data.get('yearly_limit', data['monthly_limit'] * 12))),
        'alert_threshold': data.get('alert_threshold', 80),  # 80% of budget
        'is_active': True,
        'created_at': datetime.now().isoformat()
    }
    
    if budgets_table:
        budgets_table.put_item(Item=budget)
    else:
        save_budget_locally(budget)
    return jsonify({'msg': 'Budget created successfully', 'budget_id': budget['budget_id']}), 201

@app.route('/api/expenses/recurring', methods=['POST'])
@jwt_required()
def setup_recurring_expense():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    # Create recurring expense template
    recurring_expense = {
        'recurring_id': str(uuid.uuid4()),
        'user_id': user_id,
        'template_name': data['template_name'],
        'category': data['category'],
        'description': data['description'],
        'amount': Decimal(str(data['amount'])),
        'frequency': data['frequency'],  # daily, weekly, monthly, yearly
        'start_date': data['start_date'],
        'end_date': data.get('end_date', ''),
        'next_occurrence': calculate_next_occurrence(data['start_date'], data['frequency']),
        'is_active': True,
        'created_at': datetime.now().isoformat()
    }
    
    # Store in recurring expenses table
    recurring_table = dynamodb.Table('TextileRecurringExpenses')
    recurring_table.put_item(Item=recurring_expense)
    
    return jsonify({'msg': 'Recurring expense setup successfully'}), 201

@app.route('/api/expenses/approval', methods=['PUT'])
@jwt_required()
def approve_expense():
    data = request.get_json()
    expense_id = data['expense_id']
    action = data['action']  # approve, reject
    
    try:
        expenses_table.update_item(
            Key={'expense_id': expense_id},
            UpdateExpression='SET approval_status = :status, approved_at = :timestamp',
            ExpressionAttributeValues={
                ':status': action + 'd',
                ':timestamp': datetime.now().isoformat()
            }
        )
        return jsonify({'msg': f'Expense {action}d successfully'})
    except Exception as e:
        return jsonify({'msg': 'Error updating expense approval'}), 500

# ===================== HELPER FUNCTIONS =====================

def auto_categorize_expense(description, amount):
    """AI-powered expense categorization"""
    description_lower = description.lower()
    
    categories = {
        'fabric': ['fabric', 'cloth', 'material', 'cotton', 'silk', 'wool'],
        'labor': ['salary', 'wage', 'tailor', 'worker', 'staff'],
        'utilities': ['electricity', 'water', 'internet', 'phone', 'rent'],
        'marketing': ['advertisement', 'promotion', 'social media', 'flyer'],
        'equipment': ['machine', 'sewing', 'iron', 'equipment', 'tool'],
        'transport': ['fuel', 'delivery', 'shipping', 'transport', 'courier'],
        'office': ['stationery', 'paper', 'pen', 'office', 'supplies']
    }
    
    for category, keywords in categories.items():
        if any(keyword in description_lower for keyword in keywords):
            return category.title()
    
    # Amount-based categorization
    if amount > 50000:
        return 'Major Purchase'
    elif amount < 500:
        return 'Miscellaneous'
    
    return 'General'

def check_budget_limits(user_id, category, amount):
    """Check if expense exceeds budget limits"""
    if not budgets_table:
        return None
        
    try:
        response = budgets_table.scan(
            FilterExpression='user_id = :uid AND category = :cat',
            ExpressionAttributeValues={
                ':uid': user_id,
                ':cat': category
            }
        )
        
        if not response['Items']:
            return None
        
        budget = response['Items'][0]
        current_month = datetime.now().strftime('%Y-%m')
        
        # Get current month expenses for this category
        month_expenses = get_category_expenses_for_month(user_id, category, current_month)
        total_spent = sum(float(e['amount']) for e in month_expenses) + amount
        
        monthly_limit = float(budget['monthly_limit'])
        utilization = (total_spent / monthly_limit) * 100
        
        if utilization > float(budget['alert_threshold']):
            return {
                'alert': True,
                'message': f'Budget alert: {utilization:.1f}% of monthly limit used',
                'remaining': monthly_limit - total_spent
            }
        
        return {'alert': False, 'utilization': utilization}
        
    except Exception:
        return None

def get_expenses_by_period(user_id, period):
    """Get expenses filtered by time period"""
    if not expenses_table:
        return load_expenses_locally(user_id, period)
        
    end_date = datetime.now()
    
    if period == 'month':
        start_date = end_date.replace(day=1)
    elif period == 'quarter':
        start_date = end_date - timedelta(days=90)
    elif period == 'year':
        start_date = end_date.replace(month=1, day=1)
    else:
        start_date = end_date - timedelta(days=30)
    
    try:
        response = expenses_table.scan(
            FilterExpression='user_id = :uid AND #date BETWEEN :start AND :end',
            ExpressionAttributeNames={'#date': 'date'},
            ExpressionAttributeValues={
                ':uid': user_id,
                ':start': start_date.strftime('%Y-%m-%d'),
                ':end': end_date.strftime('%Y-%m-%d')
            }
        )
        return response['Items']
    except Exception:
        return []

def get_category_breakdown(expenses):
    """Analyze expenses by category"""
    breakdown = defaultdict(lambda: {'amount': 0, 'count': 0})
    
    for expense in expenses:
        category = expense['category']
        amount = float(expense['amount'])
        breakdown[category]['amount'] += amount
        breakdown[category]['count'] += 1
    
    return dict(breakdown)

def detect_spending_anomalies(expenses):
    """Detect unusual spending patterns"""
    if len(expenses) < 10:
        return []
    
    amounts = [float(e['amount']) for e in expenses]
    
    if np:
        mean_amount = np.mean(amounts)
        std_amount = np.std(amounts)
    else:
        mean_amount = sum(amounts) / len(amounts)
        variance = sum((x - mean_amount) ** 2 for x in amounts) / len(amounts)
        std_amount = variance ** 0.5
    
    anomalies = []
    for expense in expenses:
        amount = float(expense['amount'])
        z_score = abs(amount - mean_amount) / std_amount if std_amount > 0 else 0
        
        if z_score > 2:  # More than 2 standard deviations
            anomalies.append({
                'expense_id': expense['expense_id'],
                'amount': amount,
                'description': expense['description'],
                'date': expense['date'],
                'anomaly_score': z_score,
                'type': 'high_amount' if amount > mean_amount else 'low_amount'
            })
    
    return anomalies

def identify_cost_savings(expenses):
    """Identify potential cost-saving opportunities"""
    opportunities = []
    
    # Group by vendor
    vendor_spending = defaultdict(list)
    for expense in expenses:
        if expense.get('vendor'):
            vendor_spending[expense['vendor']].append(float(expense['amount']))
    
    # Find high-spending vendors
    for vendor, amounts in vendor_spending.items():
        total_spent = sum(amounts)
        if total_spent > 10000 and len(amounts) > 5:
            opportunities.append({
                'type': 'vendor_negotiation',
                'vendor': vendor,
                'total_spent': total_spent,
                'suggestion': f'Consider negotiating better rates with {vendor}',
                'potential_savings': total_spent * 0.1  # Assume 10% savings
            })
    
    # Find recurring high expenses
    category_totals = defaultdict(float)
    for expense in expenses:
        category_totals[expense['category']] += float(expense['amount'])
    
    for category, total in category_totals.items():
        if total > 20000:
            opportunities.append({
                'type': 'category_optimization',
                'category': category,
                'total_spent': total,
                'suggestion': f'Review {category} expenses for optimization',
                'potential_savings': total * 0.05  # Assume 5% savings
            })
    
    return opportunities

def forecast_future_expenses(expenses):
    """Simple expense forecasting based on historical data"""
    if len(expenses) < 6:
        return {'error': 'Insufficient data for forecasting'}
    
    # Group by month
    monthly_totals = defaultdict(float)
    for expense in expenses:
        month_key = expense['date'][:7]  # YYYY-MM
        monthly_totals[month_key] += float(expense['amount'])
    
    # Calculate trend
    months = sorted(monthly_totals.keys())
    amounts = [monthly_totals[month] for month in months]
    
    if len(amounts) >= 3:
        # Simple linear trend
        recent_avg = sum(amounts[-3:]) / 3
        older_avg = sum(amounts[:-3]) / len(amounts[:-3]) if len(amounts) > 3 else recent_avg
        
        trend = (recent_avg - older_avg) / older_avg * 100 if older_avg > 0 else 0
        
        # Forecast next 3 months
        next_month_base = recent_avg
        forecasts = []
        for i in range(1, 4):
            forecast_amount = next_month_base * (1 + trend/100) ** i
            forecasts.append({
                'month': (datetime.now() + timedelta(days=30*i)).strftime('%Y-%m'),
                'predicted_amount': round(forecast_amount, 2),
                'confidence': max(0.5, 1 - abs(trend)/100)  # Lower confidence for high trends
            })
        
        return {
            'trend_percentage': round(trend, 2),
            'forecasts': forecasts,
            'recommendation': 'Increasing trend detected' if trend > 5 else 'Stable spending pattern'
        }
    
    return {'error': 'Insufficient data for trend analysis'}

@app.route('/api/expenses/overview')
def expenses_overview():
    """Get expense overview for health check"""
    return jsonify({
        'status': 'running',
        'service': 'Advanced Expense Tracker',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5003))
    print(f"Advanced Expense Tracker starting on port {port}")
    app.run(debug=False, host='0.0.0.0', port=port)