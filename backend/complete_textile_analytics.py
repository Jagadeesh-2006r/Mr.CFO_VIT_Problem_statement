import boto3
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import json
from datetime import datetime, timedelta
from decimal import Decimal
import uuid
import numpy as np
from collections import defaultdict
import pandas as pd

app = Flask(__name__)
CORS(app)
app.config['JWT_SECRET_KEY'] = 'your-secret-key'
jwt = JWTManager(app)

# AWS Services
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
s3 = boto3.client('s3', region_name='us-east-1')

# Tables
expenses_table = dynamodb.Table('TextileExpenses')
sales_table = dynamodb.Table('TextileSales')
inventory_table = dynamodb.Table('TextileInventory')
customers_table = dynamodb.Table('TextileCustomers')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, obj).default(obj)

# ===================== COMPREHENSIVE BUSINESS ANALYTICS =====================

@app.route('/api/analytics/business-overview', methods=['GET'])
@jwt_required()
def business_overview():
    user_id = get_jwt_identity()
    period = request.args.get('period', 'month')
    
    # Get all business data
    expenses = get_user_data(expenses_table, user_id, period)
    sales = get_user_data(sales_table, user_id, period)
    inventory = get_user_data(inventory_table, user_id)
    
    # Calculate key metrics
    total_revenue = sum(float(s.get('total_amount', 0)) for s in sales)
    total_expenses = sum(float(e.get('amount', 0)) for e in expenses)
    gross_profit = total_revenue - total_expenses
    profit_margin = (gross_profit / total_revenue * 100) if total_revenue > 0 else 0
    
    # Inventory value
    inventory_value = sum(float(i.get('quantity', 0)) * float(i.get('unit_price', 0)) for i in inventory)
    
    # Growth metrics
    growth_metrics = calculate_growth_metrics(user_id, period)
    
    overview = {
        'financial_summary': {
            'total_revenue': total_revenue,
            'total_expenses': total_expenses,
            'gross_profit': gross_profit,
            'profit_margin': profit_margin,
            'inventory_value': inventory_value,
            'roi': (gross_profit / total_expenses * 100) if total_expenses > 0 else 0
        },
        'growth_metrics': growth_metrics,
        'operational_metrics': {
            'total_transactions': len(sales),
            'average_order_value': total_revenue / len(sales) if sales else 0,
            'inventory_turnover': calculate_inventory_turnover(sales, inventory),
            'customer_count': len(set(s.get('customer_name', '') for s in sales if s.get('customer_name')))
        },
        'alerts': generate_business_alerts(expenses, sales, inventory)
    }
    
    return json.dumps(overview, cls=DecimalEncoder)

@app.route('/api/analytics/advanced-charts', methods=['GET'])
@jwt_required()
def advanced_charts():
    user_id = get_jwt_identity()
    chart_type = request.args.get('type', 'all')
    
    expenses = get_user_data(expenses_table, user_id)
    sales = get_user_data(sales_table, user_id)
    
    charts = {}
    
    if chart_type in ['all', 'profit_trend']:
        charts['profit_trend'] = generate_profit_trend_chart(expenses, sales)
    
    if chart_type in ['all', 'category_performance']:
        charts['category_performance'] = generate_category_performance_chart(sales)
    
    if chart_type in ['all', 'expense_heatmap']:
        charts['expense_heatmap'] = generate_expense_heatmap(expenses)
    
    if chart_type in ['all', 'cash_flow']:
        charts['cash_flow'] = generate_cash_flow_chart(expenses, sales)
    
    if chart_type in ['all', 'seasonal_analysis']:
        charts['seasonal_analysis'] = generate_seasonal_analysis(sales)
    
    if chart_type in ['all', 'vendor_analysis']:
        charts['vendor_analysis'] = generate_vendor_analysis(expenses)
    
    return json.dumps(charts, cls=DecimalEncoder)

@app.route('/api/analytics/predictive-insights', methods=['GET'])
@jwt_required()
def predictive_insights():
    user_id = get_jwt_identity()
    
    # Get historical data
    expenses = get_user_data(expenses_table, user_id)
    sales = get_user_data(sales_table, user_id)
    
    insights = {
        'revenue_forecast': forecast_revenue(sales),
        'expense_prediction': predict_expenses(expenses),
        'inventory_recommendations': generate_inventory_recommendations(sales, get_user_data(inventory_table, user_id)),
        'seasonal_predictions': predict_seasonal_trends(sales),
        'risk_assessment': assess_business_risks(expenses, sales),
        'optimization_opportunities': identify_optimization_opportunities(expenses, sales)
    }
    
    return json.dumps(insights, cls=DecimalEncoder)

@app.route('/api/analytics/custom-reports', methods=['POST'])
@jwt_required()
def generate_custom_report():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    report_config = {
        'report_id': str(uuid.uuid4()),
        'user_id': user_id,
        'report_name': data['report_name'],
        'date_range': data['date_range'],
        'metrics': data['metrics'],
        'filters': data.get('filters', {}),
        'chart_types': data.get('chart_types', []),
        'created_at': datetime.now().isoformat()
    }
    
    # Generate report data
    report_data = generate_report_data(user_id, report_config)
    
    # Save report to S3
    report_key = f"reports/{user_id}/{report_config['report_id']}.json"
    s3.put_object(
        Bucket='textile-boutique-reports',
        Key=report_key,
        Body=json.dumps(report_data, cls=DecimalEncoder),
        ContentType='application/json'
    )
    
    # Store report metadata
    reports_table = dynamodb.Table('TextileReports')
    reports_table.put_item(Item={
        **report_config,
        'report_url': f"https://textile-boutique-reports.s3.amazonaws.com/{report_key}",
        'status': 'completed'
    })
    
    return jsonify({
        'msg': 'Custom report generated successfully',
        'report_id': report_config['report_id'],
        'report_url': f"https://textile-boutique-reports.s3.amazonaws.com/{report_key}"
    })

@app.route('/api/analytics/kpi-dashboard', methods=['GET'])
@jwt_required()
def kpi_dashboard():
    user_id = get_jwt_identity()
    
    # Get data for different time periods
    current_month = get_user_data_by_month(user_id, datetime.now().strftime('%Y-%m'))
    previous_month = get_user_data_by_month(user_id, (datetime.now() - timedelta(days=30)).strftime('%Y-%m'))
    
    kpis = {
        'revenue_kpis': calculate_revenue_kpis(current_month, previous_month),
        'expense_kpis': calculate_expense_kpis(current_month, previous_month),
        'profitability_kpis': calculate_profitability_kpis(current_month, previous_month),
        'operational_kpis': calculate_operational_kpis(current_month, previous_month),
        'customer_kpis': calculate_customer_kpis(current_month, previous_month),
        'inventory_kpis': calculate_inventory_kpis(user_id)
    }
    
    return json.dumps(kpis, cls=DecimalEncoder)

# ===================== HELPER FUNCTIONS =====================

def get_user_data(table, user_id, period=None):
    """Get user data from any table with optional period filter"""
    try:
        if period:
            end_date = datetime.now()
            if period == 'month':
                start_date = end_date.replace(day=1)
            elif period == 'quarter':
                start_date = end_date - timedelta(days=90)
            elif period == 'year':
                start_date = end_date.replace(month=1, day=1)
            else:
                start_date = end_date - timedelta(days=30)
            
            response = table.scan(
                FilterExpression='user_id = :uid AND #date BETWEEN :start AND :end',
                ExpressionAttributeNames={'#date': 'date'},
                ExpressionAttributeValues={
                    ':uid': user_id,
                    ':start': start_date.strftime('%Y-%m-%d'),
                    ':end': end_date.strftime('%Y-%m-%d')
                }
            )
        else:
            response = table.scan(
                FilterExpression='user_id = :uid',
                ExpressionAttributeValues={':uid': user_id}
            )
        
        return response['Items']
    except Exception:
        return []

def generate_profit_trend_chart(expenses, sales):
    """Generate profit trend over time"""
    # Group by month
    monthly_data = defaultdict(lambda: {'revenue': 0, 'expenses': 0})
    
    for sale in sales:
        month = sale['date'][:7]
        monthly_data[month]['revenue'] += float(sale.get('total_amount', 0))
    
    for expense in expenses:
        month = expense['date'][:7]
        monthly_data[month]['expenses'] += float(expense.get('amount', 0))
    
    months = sorted(monthly_data.keys())
    profits = [monthly_data[month]['revenue'] - monthly_data[month]['expenses'] for month in months]
    revenues = [monthly_data[month]['revenue'] for month in months]
    expense_amounts = [monthly_data[month]['expenses'] for month in months]
    
    return {
        'type': 'line',
        'labels': months,
        'datasets': [
            {'label': 'Profit', 'data': profits, 'color': '#28a745'},
            {'label': 'Revenue', 'data': revenues, 'color': '#007bff'},
            {'label': 'Expenses', 'data': expense_amounts, 'color': '#dc3545'}
        ]
    }

def generate_category_performance_chart(sales):
    """Generate category performance analysis"""
    category_data = defaultdict(lambda: {'revenue': 0, 'quantity': 0, 'transactions': 0})
    
    for sale in sales:
        category = sale.get('category', 'Unknown')
        category_data[category]['revenue'] += float(sale.get('total_amount', 0))
        category_data[category]['quantity'] += int(sale.get('quantity', 0))
        category_data[category]['transactions'] += 1
    
    categories = list(category_data.keys())
    revenues = [category_data[cat]['revenue'] for cat in categories]
    quantities = [category_data[cat]['quantity'] for cat in categories]
    
    return {
        'revenue_chart': {
            'type': 'bar',
            'labels': categories,
            'data': revenues,
            'title': 'Revenue by Category'
        },
        'quantity_chart': {
            'type': 'doughnut',
            'labels': categories,
            'data': quantities,
            'title': 'Quantity Sold by Category'
        }
    }

def forecast_revenue(sales):
    """Simple revenue forecasting using linear regression"""
    if len(sales) < 6:
        return {'error': 'Insufficient data for forecasting'}
    
    # Group by month and calculate trend
    monthly_revenue = defaultdict(float)
    for sale in sales:
        month = sale['date'][:7]
        monthly_revenue[month] += float(sale.get('total_amount', 0))
    
    months = sorted(monthly_revenue.keys())
    revenues = [monthly_revenue[month] for month in months]
    
    if len(revenues) >= 3:
        # Simple trend calculation
        recent_avg = sum(revenues[-3:]) / 3
        older_avg = sum(revenues[:-3]) / len(revenues[:-3]) if len(revenues) > 3 else recent_avg
        growth_rate = (recent_avg - older_avg) / older_avg if older_avg > 0 else 0
        
        # Forecast next 6 months
        forecasts = []
        base_amount = recent_avg
        
        for i in range(1, 7):
            forecast_amount = base_amount * (1 + growth_rate) ** i
            forecast_month = (datetime.now() + timedelta(days=30*i)).strftime('%Y-%m')
            forecasts.append({
                'month': forecast_month,
                'predicted_revenue': round(forecast_amount, 2),
                'confidence': max(0.6, 1 - abs(growth_rate))
            })
        
        return {
            'growth_rate': round(growth_rate * 100, 2),
            'forecasts': forecasts,
            'trend': 'increasing' if growth_rate > 0.02 else 'stable' if growth_rate > -0.02 else 'decreasing'
        }
    
    return {'error': 'Insufficient data for trend analysis'}

def assess_business_risks(expenses, sales):
    """Assess various business risks"""
    risks = []
    
    # Revenue concentration risk
    if sales:
        customer_revenue = defaultdict(float)
        for sale in sales:
            customer = sale.get('customer_name', 'Unknown')
            customer_revenue[customer] += float(sale.get('total_amount', 0))
        
        total_revenue = sum(customer_revenue.values())
        top_customer_share = max(customer_revenue.values()) / total_revenue if total_revenue > 0 else 0
        
        if top_customer_share > 0.3:
            risks.append({
                'type': 'customer_concentration',
                'severity': 'high' if top_customer_share > 0.5 else 'medium',
                'description': f'Top customer represents {top_customer_share*100:.1f}% of revenue',
                'recommendation': 'Diversify customer base to reduce dependency'
            })
    
    # Cash flow risk
    if expenses and sales:
        monthly_cash_flow = calculate_monthly_cash_flow(expenses, sales)
        negative_months = sum(1 for cf in monthly_cash_flow.values() if cf < 0)
        
        if negative_months > len(monthly_cash_flow) * 0.3:
            risks.append({
                'type': 'cash_flow',
                'severity': 'high',
                'description': f'{negative_months} months with negative cash flow',
                'recommendation': 'Improve cash flow management and maintain reserves'
            })
    
    # Expense volatility risk
    if len(expenses) > 6:
        monthly_expenses = defaultdict(float)
        for expense in expenses:
            month = expense['date'][:7]
            monthly_expenses[month] += float(expense.get('amount', 0))
        
        expense_amounts = list(monthly_expenses.values())
        if len(expense_amounts) > 1:
            cv = np.std(expense_amounts) / np.mean(expense_amounts) if np.mean(expense_amounts) > 0 else 0
            
            if cv > 0.3:
                risks.append({
                    'type': 'expense_volatility',
                    'severity': 'medium',
                    'description': f'High expense volatility (CV: {cv:.2f})',
                    'recommendation': 'Implement better expense planning and budgeting'
                })
    
    return risks

def calculate_monthly_cash_flow(expenses, sales):
    """Calculate monthly cash flow"""
    monthly_data = defaultdict(lambda: {'inflow': 0, 'outflow': 0})
    
    for sale in sales:
        month = sale['date'][:7]
        monthly_data[month]['inflow'] += float(sale.get('total_amount', 0))
    
    for expense in expenses:
        month = expense['date'][:7]
        monthly_data[month]['outflow'] += float(expense.get('amount', 0))
    
    return {month: data['inflow'] - data['outflow'] for month, data in monthly_data.items()}

@app.route('/api/analytics/status')
def analytics_status():
    """Get analytics status for health check"""
    return jsonify({
        'status': 'running',
        'service': 'Complete Textile Analytics',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5005))
    print(f"Complete Textile Analytics starting on port {port}")
    app.run(debug=False, host='0.0.0.0', port=port)