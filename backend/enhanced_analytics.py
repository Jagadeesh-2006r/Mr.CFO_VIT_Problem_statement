import boto3
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import json
from datetime import datetime, timedelta
from decimal import Decimal
from ml_integration import get_ml_forecast, get_ml_anomaly_detection

app = Flask(__name__)
CORS(app)
app.config['JWT_SECRET_KEY'] = 'your-secret-key'
jwt = JWTManager(app)

# AWS Services
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
expenses_table = dynamodb.Table('TextileExpenses')
sales_table = dynamodb.Table('TextileSales')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, obj).default(obj)

# ===================== ML-ENHANCED ANALYTICS =====================

@app.route('/api/analytics/ml-dashboard', methods=['GET'])
@jwt_required()
def ml_enhanced_dashboard():
    """Dashboard with ML predictions and insights"""
    user_id = get_jwt_identity()
    
    # Get traditional analytics
    expenses = get_user_expenses(user_id)
    sales = get_user_sales(user_id)
    
    # Get ML predictions
    ml_forecast = get_ml_forecast(user_id, periods=7)
    ml_anomalies = get_ml_anomaly_detection(user_id)
    
    # Combine traditional and ML analytics
    dashboard = {
        'business_metrics': {
            'total_revenue': sum(float(s.get('total_amount', 0)) for s in sales),
            'total_expenses': sum(float(e.get('amount', 0)) for e in expenses),
            'transaction_count': len(sales)
        },
        'ml_insights': {
            'forecast': ml_forecast,
            'anomaly_detection': ml_anomalies,
            'ai_recommendations': generate_ai_recommendations(sales, expenses, ml_forecast, ml_anomalies)
        },
        'risk_assessment': {
            'overall_risk': assess_overall_risk(ml_anomalies),
            'cash_flow_risk': assess_cash_flow_risk(expenses, sales),
            'growth_risk': assess_growth_risk(ml_forecast)
        }
    }
    
    return json.dumps(dashboard, cls=DecimalEncoder)

@app.route('/api/analytics/predictive-insights', methods=['GET'])
@jwt_required()
def predictive_insights():
    """Advanced predictive analytics using ML models"""
    user_id = get_jwt_identity()
    forecast_days = int(request.args.get('days', 30))
    
    # Get ML predictions
    forecast_result = get_ml_forecast(user_id, periods=forecast_days)
    anomaly_result = get_ml_anomaly_detection(user_id)
    
    # Generate insights
    insights = {
        'revenue_prediction': {
            'forecast': forecast_result,
            'confidence_level': calculate_confidence_level(forecast_result),
            'trend_analysis': analyze_trend(forecast_result)
        },
        'expense_anomalies': {
            'detection': anomaly_result,
            'pattern_analysis': analyze_expense_patterns(anomaly_result),
            'recommendations': generate_expense_recommendations(anomaly_result)
        },
        'business_optimization': {
            'cost_reduction_opportunities': identify_cost_reduction(user_id),
            'revenue_enhancement_suggestions': suggest_revenue_enhancement(user_id),
            'inventory_optimization': optimize_inventory_levels(user_id)
        }
    }
    
    return json.dumps(insights, cls=DecimalEncoder)

@app.route('/api/analytics/ai-alerts', methods=['GET'])
@jwt_required()
def ai_alerts():
    """AI-powered business alerts and warnings"""
    user_id = get_jwt_identity()
    
    # Get ML analysis
    anomaly_result = get_ml_anomaly_detection(user_id)
    forecast_result = get_ml_forecast(user_id, periods=7)
    
    alerts = []
    
    # Anomaly-based alerts
    if anomaly_result.get('status') == 'success':
        anomaly_data = anomaly_result.get('anomaly_analysis', {})
        if anomaly_data.get('anomalies_detected', 0) > 0:
            alerts.append({
                'type': 'anomaly_detected',
                'severity': 'high' if anomaly_data.get('anomalies_detected', 0) > 3 else 'medium',
                'message': f"Detected {anomaly_data.get('anomalies_detected', 0)} unusual spending patterns",
                'action': 'Review recent expenses for irregularities',
                'timestamp': datetime.now().isoformat()
            })
    
    # Forecast-based alerts
    if forecast_result.get('status') == 'success':
        forecast_data = forecast_result.get('ai_forecast', {})
        if forecast_data.get('total_predicted_profit', 0) < 0:
            alerts.append({
                'type': 'negative_forecast',
                'severity': 'high',
                'message': 'AI predicts potential losses in coming period',
                'action': 'Review expenses and consider cost reduction measures',
                'timestamp': datetime.now().isoformat()
            })
    
    # Cash flow alerts
    cash_flow_alert = check_cash_flow_health(user_id)
    if cash_flow_alert:
        alerts.append(cash_flow_alert)
    
    return jsonify({
        'alerts': alerts,
        'alert_count': len(alerts),
        'last_updated': datetime.now().isoformat()
    })

# ===================== HELPER FUNCTIONS =====================

def get_user_expenses(user_id):
    """Get user expenses from DynamoDB"""
    try:
        response = expenses_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id}
        )
        return response['Items']
    except Exception:
        return []

def get_user_sales(user_id):
    """Get user sales from DynamoDB"""
    try:
        response = sales_table.scan(
            FilterExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id}
        )
        return response['Items']
    except Exception:
        return []

def generate_ai_recommendations(sales, expenses, forecast, anomalies):
    """Generate AI-powered business recommendations"""
    recommendations = []
    
    # Revenue recommendations
    if forecast.get('status') == 'success':
        forecast_data = forecast.get('ai_forecast', {})
        if forecast_data.get('total_predicted_profit', 0) > 0:
            recommendations.append({
                'type': 'revenue_growth',
                'priority': 'high',
                'suggestion': 'AI predicts positive growth - consider expanding inventory',
                'impact': 'Potential 15-20% revenue increase'
            })
    
    # Cost optimization recommendations
    if anomalies.get('status') == 'success':
        anomaly_data = anomalies.get('anomaly_analysis', {})
        if anomaly_data.get('anomalies_detected', 0) > 0:
            recommendations.append({
                'type': 'cost_optimization',
                'priority': 'medium',
                'suggestion': 'Review flagged expenses for potential cost savings',
                'impact': 'Potential 5-10% cost reduction'
            })
    
    return recommendations

def assess_overall_risk(anomaly_result):
    """Assess overall business risk based on ML analysis"""
    if anomaly_result.get('status') != 'success':
        return 'UNKNOWN'
    
    anomaly_data = anomaly_result.get('anomaly_analysis', {})
    anomaly_count = anomaly_data.get('anomalies_detected', 0)
    
    if anomaly_count > 5:
        return 'HIGH'
    elif anomaly_count > 2:
        return 'MEDIUM'
    else:
        return 'LOW'

def calculate_confidence_level(forecast_result):
    """Calculate confidence level for ML predictions"""
    if forecast_result.get('status') != 'success':
        return 0.0
    
    # Extract confidence from AI forecast
    forecast_data = forecast_result.get('ai_forecast', {})
    predictions = forecast_data.get('predictions', [])
    
    if predictions:
        avg_confidence = sum(p.get('ai_confidence', 0.5) for p in predictions) / len(predictions)
        return round(avg_confidence * 100, 1)
    
    return 50.0  # Default confidence

def check_cash_flow_health(user_id):
    """Check cash flow health and generate alerts"""
    expenses = get_user_expenses(user_id)
    sales = get_user_sales(user_id)
    
    # Calculate recent cash flow (last 7 days)
    recent_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    
    recent_expenses = sum(float(e.get('amount', 0)) for e in expenses 
                         if e.get('date', '') >= recent_date)
    recent_revenue = sum(float(s.get('total_amount', 0)) for s in sales 
                        if s.get('date', '') >= recent_date)
    
    cash_flow = recent_revenue - recent_expenses
    
    if cash_flow < 0:
        return {
            'type': 'negative_cash_flow',
            'severity': 'high',
            'message': f'Negative cash flow of Rs.{abs(cash_flow):,.2f} in last 7 days',
            'action': 'Monitor expenses closely and accelerate collections',
            'timestamp': datetime.now().isoformat()
        }
    
    return None

@app.route('/api/enhanced/status')
def enhanced_status():
    """Get enhanced analytics status for health check"""
    return jsonify({
        'status': 'running',
        'service': 'Enhanced Analytics',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5007))
    print(f"Enhanced Analytics starting on port {port}")
    app.run(debug=False, host='0.0.0.0', port=port)