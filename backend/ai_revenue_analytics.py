#!/usr/bin/env python3
"""
AI-Powered Revenue Analytics Backend
Processes sales JSON data and provides comprehensive revenue analytics
"""

import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from collections import defaultdict
import warnings
warnings.filterwarnings('ignore')

# ML Libraries
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
import joblib

app = Flask(__name__)
CORS(app)

class AIRevenueAnalytics:
    def __init__(self):
        self.sales_data = []
        self.processed_data = None
        self.ml_models = {}
        self.load_sales_data()
        
    def load_sales_data(self):
        """Load sales data from JSON files"""
        try:
            # Load from income/sales JSON files
            sales_files = [
                'data_input_pages/income_data.json',
                'data_input_pages/sales_data.json',
                'models/sales.json',
                'income.json',
                'sales.json'
            ]
            
            for file_path in sales_files:
                if os.path.exists(file_path):
                    with open(file_path, 'r') as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            self.sales_data.extend(data)
                        else:
                            self.sales_data.append(data)
            
            # Convert to DataFrame for analysis
            if self.sales_data:
                self.processed_data = pd.DataFrame(self.sales_data)
                self.processed_data['date'] = pd.to_datetime(self.processed_data['date'])
                self.processed_data['amount'] = pd.to_numeric(self.processed_data['amount'], errors='coerce')
                
                # Remove rows with NaN values
                self.processed_data = self.processed_data.dropna(subset=['date', 'amount'])
                
        except Exception as e:
            print(f"Error loading sales data: {e}")
            self.generate_sample_data()
    
    def generate_sample_data(self):
        """Generate sample sales data for demonstration"""
        categories = ['Cotton Fabric', 'Silk Fabric', 'Polyester', 'Wool', 'Linen', 'Denim']
        materials = ['Cotton', 'Silk', 'Polyester', 'Wool', 'Linen', 'Synthetic']
        
        sample_data = []
        for i in range(100):
            date = datetime.now() - timedelta(days=np.random.randint(0, 365))
            sample_data.append({
                'id': f'sale_{i}',
                'date': date.strftime('%Y-%m-%d'),
                'category': np.random.choice(categories),
                'material': np.random.choice(materials),
                'amount': round(np.random.uniform(500, 50000), 2),
                'quantity': np.random.randint(1, 100),
                'customer': f'Customer_{i}',
                'product_name': f'Product_{np.random.randint(1, 20)}'
            })
        
        self.sales_data = sample_data
        self.processed_data = pd.DataFrame(sample_data)
        self.processed_data['date'] = pd.to_datetime(self.processed_data['date'])
        self.processed_data['amount'] = pd.to_numeric(self.processed_data['amount'])

    def get_revenue_overview(self):
        """Get comprehensive revenue overview with AI insights"""
        if self.processed_data is None or self.processed_data.empty:
            return {'error': 'No sales data available'}
        
        df = self.processed_data
        
        # Basic metrics
        total_revenue = df['amount'].sum()
        avg_revenue = df['amount'].mean()
        total_transactions = len(df)
        
        # Time-based analysis
        df['month'] = df['date'].dt.to_period('M')
        monthly_revenue = df.groupby('month')['amount'].sum().to_dict()
        monthly_revenue = {str(k): float(v) for k, v in monthly_revenue.items()}
        
        # Growth analysis using ML
        growth_prediction = self.predict_revenue_growth()
        
        return {
            'total_revenue': float(total_revenue),
            'average_revenue': float(avg_revenue),
            'total_transactions': int(total_transactions),
            'monthly_revenue': monthly_revenue,
            'growth_prediction': growth_prediction,
            'last_updated': datetime.now().isoformat()
        }

    def get_material_analytics(self):
        """AI-powered material-based revenue analytics"""
        if self.processed_data is None or self.processed_data.empty:
            return {'error': 'No sales data available'}
        
        df = self.processed_data
        
        # Handle missing material column
        if 'material' not in df.columns:
            df['material'] = df.get('category', 'Unknown')
        
        # Handle missing quantity column
        if 'quantity' not in df.columns:
            df['quantity'] = 1
        
        # Material revenue analysis
        material_revenue = df.groupby('material').agg({
            'amount': ['sum', 'mean', 'count'],
            'quantity': 'sum'
        }).round(2)
        
        material_data = []
        total_revenue = df['amount'].sum()
        
        for material in material_revenue.index:
            revenue = material_revenue.loc[material, ('amount', 'sum')]
            avg_revenue = material_revenue.loc[material, ('amount', 'mean')]
            transactions = material_revenue.loc[material, ('amount', 'count')]
            quantity = material_revenue.loc[material, ('quantity', 'sum')]
            percentage = (revenue / total_revenue) * 100
            
            material_data.append({
                'material': material,
                'revenue': float(revenue),
                'average_revenue': float(avg_revenue),
                'transactions': int(transactions),
                'quantity': int(quantity),
                'percentage': float(percentage),
                'performance_score': self.calculate_material_performance(material, df)
            })
        
        # Sort by revenue
        material_data.sort(key=lambda x: x['revenue'], reverse=True)
        
        return {
            'materials': material_data,
            'top_performer': material_data[0] if material_data else None,
            'insights': self.generate_material_insights(material_data)
        }

    def get_category_analytics(self):
        """AI-powered category-based revenue analytics"""
        if self.processed_data is None or self.processed_data.empty:
            return {'error': 'No sales data available'}
        
        df = self.processed_data
        
        # Handle missing category column
        if 'category' not in df.columns:
            df['category'] = 'General'
        
        # Handle missing quantity column
        if 'quantity' not in df.columns:
            df['quantity'] = 1
        
        # Category analysis with ML clustering
        category_stats = df.groupby('category').agg({
            'amount': ['sum', 'mean', 'std', 'count'],
            'quantity': 'sum'
        }).round(2)
        
        category_data = []
        total_revenue = df['amount'].sum()
        
        for category in category_stats.index:
            revenue = category_stats.loc[category, ('amount', 'sum')]
            avg_revenue = category_stats.loc[category, ('amount', 'mean')]
            std_revenue = category_stats.loc[category, ('amount', 'std')]
            transactions = category_stats.loc[category, ('amount', 'count')]
            quantity = category_stats.loc[category, ('quantity', 'sum')]
            percentage = (revenue / total_revenue) * 100
            
            category_data.append({
                'category': category,
                'revenue': float(revenue),
                'average_revenue': float(avg_revenue),
                'revenue_volatility': float(std_revenue) if not pd.isna(std_revenue) else 0,
                'transactions': int(transactions),
                'quantity': int(quantity),
                'percentage': float(percentage),
                'trend_score': self.calculate_category_trend(category, df)
            })
        
        category_data.sort(key=lambda x: x['revenue'], reverse=True)
        
        return {
            'categories': category_data,
            'market_leader': category_data[0] if category_data else None,
            'insights': self.generate_category_insights(category_data)
        }

    def get_time_series_analytics(self):
        """Advanced time-series revenue analytics with forecasting"""
        if self.processed_data is None or self.processed_data.empty:
            return {'error': 'No sales data available'}
        
        df = self.processed_data.copy()
        
        # Daily revenue
        daily_revenue = df.groupby(df['date'].dt.date)['amount'].sum().reset_index()
        daily_revenue.columns = ['date', 'revenue']
        daily_revenue['date'] = daily_revenue['date'].astype(str)
        
        # Weekly revenue
        df['week'] = df['date'].dt.to_period('W')
        weekly_revenue = df.groupby('week')['amount'].sum().reset_index()
        weekly_revenue['week'] = weekly_revenue['week'].astype(str)
        
        # Monthly revenue with trends
        df['month'] = df['date'].dt.to_period('M')
        monthly_revenue = df.groupby('month')['amount'].sum().reset_index()
        monthly_revenue['month'] = monthly_revenue['month'].astype(str)
        
        # Revenue forecasting
        forecast = self.generate_revenue_forecast(df)
        
        return {
            'daily_revenue': daily_revenue.to_dict('records'),
            'weekly_revenue': weekly_revenue.to_dict('records'),
            'monthly_revenue': monthly_revenue.to_dict('records'),
            'forecast': forecast,
            'seasonal_insights': self.analyze_seasonality(df)
        }

    def get_performance_metrics(self):
        """AI-powered performance metrics and KPIs"""
        if self.processed_data is None or self.processed_data.empty:
            return {'error': 'No sales data available'}
        
        df = self.processed_data
        
        # Calculate advanced KPIs
        total_revenue = df['amount'].sum()
        total_quantity = df['quantity'].sum() if 'quantity' in df.columns else 0
        avg_order_value = df['amount'].mean()
        
        # Revenue per unit
        revenue_per_unit = total_revenue / total_quantity if total_quantity > 0 else 0
        
        # Customer metrics
        unique_customers = df['customer'].nunique() if 'customer' in df.columns else 0
        revenue_per_customer = total_revenue / unique_customers if unique_customers > 0 else 0
        
        # Performance scoring using ML
        performance_score = self.calculate_overall_performance(df)
        
        return {
            'total_revenue': float(total_revenue),
            'total_quantity': int(total_quantity),
            'average_order_value': float(avg_order_value),
            'revenue_per_unit': float(revenue_per_unit),
            'unique_customers': int(unique_customers),
            'revenue_per_customer': float(revenue_per_customer),
            'performance_score': performance_score,
            'efficiency_metrics': self.calculate_efficiency_metrics(df),
            'ai_recommendations': self.generate_ai_recommendations(df)
        }

    def predict_revenue_growth(self):
        """ML-based revenue growth prediction"""
        if self.processed_data is None or len(self.processed_data) < 10:
            return {'prediction': 0, 'confidence': 0}
        
        df = self.processed_data.copy()
        df['days_since_start'] = (df['date'] - df['date'].min()).dt.days
        
        # Prepare data for ML model
        X = df[['days_since_start']].values
        y = df['amount'].values
        
        # Remove NaN values
        mask = ~(np.isnan(X).any(axis=1) | np.isnan(y))
        X = X[mask]
        y = y[mask]
        
        if len(X) < 2:
            return {'growth_rate': 0, 'predicted_revenue': 0, 'confidence': 0}
        
        # Train simple linear regression
        model = LinearRegression()
        model.fit(X, y)
        
        # Predict next 30 days
        future_days = np.array([[df['days_since_start'].max() + i] for i in range(1, 31)])
        predictions = model.predict(future_days)
        
        growth_rate = (predictions.mean() - y.mean()) / y.mean() * 100
        
        return {
            'growth_rate': float(growth_rate),
            'predicted_revenue': float(predictions.sum()),
            'confidence': min(abs(model.score(X, y)) * 100, 95)
        }

    def calculate_material_performance(self, material, df):
        """Calculate AI-based material performance score"""
        material_data = df[df['material'] == material]
        
        # Factors: revenue, consistency, growth
        revenue_score = (material_data['amount'].sum() / df['amount'].sum()) * 40
        consistency_score = (1 / (material_data['amount'].std() / material_data['amount'].mean())) * 30 if material_data['amount'].std() > 0 else 30
        frequency_score = (len(material_data) / len(df)) * 30
        
        return min(revenue_score + consistency_score + frequency_score, 100)

    def calculate_category_trend(self, category, df):
        """Calculate category trend score using ML"""
        category_data = df[df['category'] == category].copy()
        
        if len(category_data) < 3:
            return 50  # Neutral score
        
        category_data = category_data.sort_values('date')
        category_data['trend'] = category_data['amount'].rolling(window=3).mean()
        
        # Calculate trend direction
        recent_trend = category_data['trend'].tail(3).mean()
        overall_avg = category_data['amount'].mean()
        
        trend_score = (recent_trend / overall_avg) * 50 + 50
        return min(max(trend_score, 0), 100)

    def generate_material_insights(self, material_data):
        """Generate AI insights for materials"""
        if not material_data:
            return []
        
        insights = []
        top_material = material_data[0]
        
        insights.append(f"{top_material['material']} is your top revenue generator with {top_material['percentage']:.1f}% market share")
        
        high_performers = [m for m in material_data if m['performance_score'] > 70]
        if high_performers:
            insights.append(f"{len(high_performers)} materials show excellent performance scores")
        
        low_performers = [m for m in material_data if m['performance_score'] < 40]
        if low_performers:
            insights.append(f"Consider optimizing {len(low_performers)} underperforming materials")
        
        return insights

    def generate_category_insights(self, category_data):
        """Generate AI insights for categories"""
        if not category_data:
            return []
        
        insights = []
        top_category = category_data[0]
        
        insights.append(f"{top_category['category']} dominates with {top_category['percentage']:.1f}% of total revenue")
        
        trending_up = [c for c in category_data if c['trend_score'] > 60]
        if trending_up:
            insights.append(f"{len(trending_up)} categories show positive growth trends")
        
        volatile_categories = [c for c in category_data if c['revenue_volatility'] > category_data[0]['average_revenue'] * 0.5]
        if volatile_categories:
            insights.append(f"{len(volatile_categories)} categories show high revenue volatility")
        
        return insights

    def generate_revenue_forecast(self, df):
        """Generate ML-based revenue forecast"""
        try:
            # Prepare monthly data for forecasting
            monthly_data = df.groupby(df['date'].dt.to_period('M'))['amount'].sum().reset_index()
            
            if len(monthly_data) < 3:
                return {'next_month': 0, 'confidence': 0}
            
            # Simple trend-based forecast
            recent_avg = monthly_data['amount'].tail(3).mean()
            overall_avg = monthly_data['amount'].mean()
            growth_factor = recent_avg / overall_avg if overall_avg > 0 else 1
            
            forecast = recent_avg * growth_factor
            
            return {
                'next_month_forecast': float(forecast),
                'confidence': min(85, max(60, 100 - abs(growth_factor - 1) * 100))
            }
        except:
            return {'next_month_forecast': 0, 'confidence': 0}

    def analyze_seasonality(self, df):
        """Analyze seasonal patterns in revenue"""
        df['month_num'] = df['date'].dt.month
        seasonal_data = df.groupby('month_num')['amount'].mean().to_dict()
        
        peak_month = max(seasonal_data, key=seasonal_data.get)
        low_month = min(seasonal_data, key=seasonal_data.get)
        
        return {
            'peak_month': int(peak_month),
            'low_month': int(low_month),
            'seasonal_variance': float(max(seasonal_data.values()) - min(seasonal_data.values())),
            'monthly_averages': {str(k): float(v) for k, v in seasonal_data.items()}
        }

    def calculate_overall_performance(self, df):
        """Calculate overall business performance score"""
        # Revenue growth
        revenue_trend = df.groupby(df['date'].dt.to_period('M'))['amount'].sum()
        growth_score = 50
        if len(revenue_trend) > 1:
            recent_growth = (revenue_trend.iloc[-1] - revenue_trend.iloc[-2]) / revenue_trend.iloc[-2] * 100
            growth_score = min(max(50 + recent_growth, 0), 100)
        
        # Consistency score
        consistency_score = min(100 - (df['amount'].std() / df['amount'].mean()) * 10, 100)
        
        # Volume score
        volume_score = min(len(df) / 10 * 10, 100)  # 10 transactions = 100 points
        
        return (growth_score + consistency_score + volume_score) / 3

    def calculate_efficiency_metrics(self, df):
        """Calculate business efficiency metrics"""
        return {
            'revenue_concentration': float(df.groupby('category')['amount'].sum().max() / df['amount'].sum() * 100),
            'transaction_frequency': float(len(df) / ((df['date'].max() - df['date'].min()).days + 1)),
            'average_deal_size': float(df['amount'].mean()),
            'revenue_stability': float(100 - (df['amount'].std() / df['amount'].mean()) * 100) if df['amount'].mean() > 0 else 0
        }

    def generate_ai_recommendations(self, df):
        """Generate AI-powered business recommendations"""
        recommendations = []
        
        # Revenue concentration analysis
        category_concentration = df.groupby('category')['amount'].sum().max() / df['amount'].sum()
        if category_concentration > 0.6:
            recommendations.append("Consider diversifying revenue streams - high concentration risk detected")
        
        # Low performers
        material_performance = df.groupby('material')['amount'].mean()
        if len(material_performance) > 1:
            low_performer = material_performance.idxmin()
            recommendations.append(f"Optimize {low_performer} material strategy - showing below-average performance")
        
        # Growth opportunities
        recent_data = df[df['date'] > (df['date'].max() - timedelta(days=30))]
        if len(recent_data) < len(df) * 0.3:
            recommendations.append("Increase sales frequency - recent activity is below historical average")
        
        return recommendations

# Flask API Routes
analytics = AIRevenueAnalytics()

@app.route('/api/revenue/overview', methods=['GET'])
def revenue_overview():
    """Get comprehensive revenue overview"""
    return jsonify(analytics.get_revenue_overview())

@app.route('/api/revenue/materials', methods=['GET'])
def material_analytics():
    """Get material-based revenue analytics"""
    return jsonify(analytics.get_material_analytics())

@app.route('/api/revenue/categories', methods=['GET'])
def category_analytics():
    """Get category-based revenue analytics"""
    return jsonify(analytics.get_category_analytics())

@app.route('/api/revenue/timeseries', methods=['GET'])
def time_series_analytics():
    """Get time-series revenue analytics"""
    return jsonify(analytics.get_time_series_analytics())

@app.route('/api/revenue/performance', methods=['GET'])
def performance_metrics():
    """Get AI-powered performance metrics"""
    return jsonify(analytics.get_performance_metrics())

@app.route('/api/revenue/refresh', methods=['POST'])
def refresh_data():
    """Refresh sales data from JSON files"""
    analytics.load_sales_data()
    return jsonify({'status': 'success', 'message': 'Data refreshed successfully'})

@app.route('/api/revenue/dashboard', methods=['GET'])
def dashboard_data():
    """Get complete dashboard data"""
    return jsonify({
        'overview': analytics.get_revenue_overview(),
        'materials': analytics.get_material_analytics(),
        'categories': analytics.get_category_analytics(),
        'performance': analytics.get_performance_metrics(),
        'timeseries': analytics.get_time_series_analytics()
    })

if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5002))
    print(f"AI Revenue Analytics Backend Starting on port {port}")
    print("Endpoints available:")
    print("  - GET /api/revenue/overview")
    print("  - GET /api/revenue/materials") 
    print("  - GET /api/revenue/categories")
    print("  - GET /api/revenue/timeseries")
    print("  - GET /api/revenue/performance")
    print("  - GET /api/revenue/dashboard")
    print("  - POST /api/revenue/refresh")
    
    app.run(debug=False, host='0.0.0.0', port=port)