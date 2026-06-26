import json
import os
from datetime import datetime, timedelta
from collections import defaultdict

# Simple ML models without external dependencies
class AdvancedAnomalyDetector:
    def detect_anomalies(self, data):
        if len(data) < 3:
            return {'anomalies': [], 'total': len(data)}
        
        amounts = [float(d.get('amount', 0)) for d in data]
        mean_amount = sum(amounts) / len(amounts)
        
        # Simple standard deviation calculation
        variance = sum((x - mean_amount) ** 2 for x in amounts) / len(amounts)
        std_dev = variance ** 0.5
        
        anomalies = []
        for i, item in enumerate(data):
            amount = float(item.get('amount', 0))
            z_score = (amount - mean_amount) / std_dev if std_dev > 0 else 0
            
            if abs(z_score) > 2:  # More than 2 standard deviations
                anomalies.append({
                    'index': i,
                    'date': item.get('date', ''),
                    'amount': amount,
                    'z_score': round(z_score, 2),
                    'type': 'high' if z_score > 0 else 'low',
                    'description': item.get('description', '')
                })
        
        return {
            'anomalies': anomalies,
            'total_records': len(data),
            'anomaly_count': len(anomalies),
            'anomaly_rate': len(anomalies) / len(data) * 100 if data else 0,
            'mean_amount': round(mean_amount, 2),
            'std_deviation': round(std_dev, 2)
        }

class AdvancedForecaster:
    def forecast_revenue(self, sales_data, periods=7):
        if len(sales_data) < 2:
            return {'forecast': [], 'trend': 'insufficient_data'}
        
        # Group by date and calculate daily totals
        daily_totals = defaultdict(float)
        for sale in sales_data:
            date = sale.get('date', '')[:10]  # YYYY-MM-DD
            daily_totals[date] += float(sale.get('total_amount', 0))
        
        # Sort by date
        sorted_dates = sorted(daily_totals.keys())
        amounts = [daily_totals[date] for date in sorted_dates]
        
        # Simple linear trend calculation
        if len(amounts) >= 3:
            recent_avg = sum(amounts[-3:]) / 3
            older_avg = sum(amounts[:-3]) / len(amounts[:-3]) if len(amounts) > 3 else recent_avg
            trend_rate = (recent_avg - older_avg) / older_avg if older_avg > 0 else 0
        else:
            recent_avg = sum(amounts) / len(amounts)
            trend_rate = 0
        
        # Generate forecast
        forecast = []
        last_date = datetime.strptime(sorted_dates[-1], '%Y-%m-%d') if sorted_dates else datetime.now()
        
        for i in range(1, periods + 1):
            forecast_date = last_date + timedelta(days=i)
            predicted_amount = recent_avg * (1 + trend_rate) ** i
            
            forecast.append({
                'date': forecast_date.strftime('%Y-%m-%d'),
                'predicted_amount': round(max(0, predicted_amount), 2),
                'confidence': max(0.5, 1 - abs(trend_rate))
            })
        
        return {
            'forecast': forecast,
            'trend': 'increasing' if trend_rate > 0.05 else 'decreasing' if trend_rate < -0.05 else 'stable',
            'trend_rate': round(trend_rate * 100, 2),
            'base_amount': round(recent_avg, 2)
        }

    def forecast_expenses(self, expense_data, periods=7):
        if len(expense_data) < 2:
            return {'forecast': [], 'trend': 'insufficient_data'}
        
        # Group by date
        daily_totals = defaultdict(float)
        for expense in expense_data:
            date = expense.get('date', '')[:10]
            daily_totals[date] += float(expense.get('amount', 0))
        
        sorted_dates = sorted(daily_totals.keys())
        amounts = [daily_totals[date] for date in sorted_dates]
        
        # Calculate trend
        if len(amounts) >= 3:
            recent_avg = sum(amounts[-3:]) / 3
            older_avg = sum(amounts[:-3]) / len(amounts[:-3]) if len(amounts) > 3 else recent_avg
            trend_rate = (recent_avg - older_avg) / older_avg if older_avg > 0 else 0
        else:
            recent_avg = sum(amounts) / len(amounts)
            trend_rate = 0
        
        # Generate forecast
        forecast = []
        last_date = datetime.strptime(sorted_dates[-1], '%Y-%m-%d') if sorted_dates else datetime.now()
        
        for i in range(1, periods + 1):
            forecast_date = last_date + timedelta(days=i)
            predicted_amount = recent_avg * (1 + trend_rate) ** i
            
            forecast.append({
                'date': forecast_date.strftime('%Y-%m-%d'),
                'predicted_amount': round(max(0, predicted_amount), 2),
                'confidence': max(0.5, 1 - abs(trend_rate))
            })
        
        return {
            'forecast': forecast,
            'trend': 'increasing' if trend_rate > 0.05 else 'decreasing' if trend_rate < -0.05 else 'stable',
            'trend_rate': round(trend_rate * 100, 2),
            'base_amount': round(recent_avg, 2)
        }

# Advanced Business Intelligence Models
class BusinessIntelligence:
    def __init__(self):
        self.anomaly_detector = AdvancedAnomalyDetector()
        self.forecaster = AdvancedForecaster()
    
    def generate_insights(self, sales_data, expense_data):
        """Generate comprehensive business insights"""
        insights = []
        
        # Revenue insights
        if sales_data:
            revenue_forecast = self.forecaster.forecast_revenue(sales_data, 30)
            if revenue_forecast['trend'] == 'increasing':
                insights.append({
                    'type': 'revenue_growth',
                    'priority': 'high',
                    'message': f"Revenue trending upward at {revenue_forecast['trend_rate']:.1f}% rate",
                    'action': 'Consider scaling operations to meet demand'
                })
        
        # Expense insights
        if expense_data:
            anomalies = self.anomaly_detector.detect_anomalies(expense_data)
            if anomalies['risk_score'] > 70:
                insights.append({
                    'type': 'expense_risk',
                    'priority': 'critical',
                    'message': f"High expense risk detected (Score: {anomalies['risk_score']})",
                    'action': 'Review expense approval processes immediately'
                })
        
        return insights

# Initialize advanced models
anomaly_detector = AdvancedAnomalyDetector()
forecaster = AdvancedForecaster()
business_intelligence = BusinessIntelligence()