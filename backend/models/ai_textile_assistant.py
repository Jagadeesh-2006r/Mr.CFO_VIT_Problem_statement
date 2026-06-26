import json
import pandas as pd
import joblib
import numpy as np
from datetime import datetime, timedelta
import openai

class AITextileAssistant:
    """AI-powered textile business assistant with ML predictions"""
    
    def __init__(self, openai_api_key=None):
        self.forecast_model = joblib.load("boutique_forecast_model.pkl")
        self.anomaly_model = joblib.load("advanced_anomaly_model.pkl")
        if openai_api_key:
            openai.api_key = openai_api_key
    
    def analyze_business_with_ai(self, user_query):
        """AI-powered business analysis with natural language"""
        
        # Get current business data
        business_data = self._get_business_insights()
        
        # AI prompt for business analysis
        prompt = f"""
        You are an AI business analyst for a textile company. Analyze the following data and respond to the user query.
        
        Business Data:
        - Total Revenue: Rs.{business_data['total_revenue']:,.2f}
        - Total Profit: Rs.{business_data['total_profit']:,.2f}
        - Profit Margin: {business_data['profit_margin']:.1f}%
        - Days of Data: {business_data['total_days']}
        - Average Daily Profit: Rs.{business_data['avg_daily_profit']:,.2f}
        
        Forecast (Next 7 days):
        - Predicted Profit: Rs.{business_data['forecast_total']:,.2f}
        - Daily Average: Rs.{business_data['forecast_avg']:,.2f}
        
        Anomalies Detected: {business_data['anomalies']}
        
        User Query: {user_query}
        
        Provide actionable business insights and recommendations.
        """
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500
            )
            ai_response = response.choices[0].message.content
        except:
            ai_response = self._generate_rule_based_response(user_query, business_data)
        
        return {
            "ai_analysis": ai_response,
            "business_data": business_data,
            "recommendations": self._get_ai_recommendations(business_data)
        }
    
    def _get_business_insights(self):
        """Extract business insights from current data"""
        try:
            with open("sales.json", "r") as f:
                sales_data = json.load(f)
            with open("purchases.json", "r") as f:
                purchases_data = json.load(f)
        except:
            return {"error": "No data available"}
        
        # Process data
        sales_df = pd.DataFrame(sales_data)
        purchases_df = pd.DataFrame(purchases_data) if purchases_data else pd.DataFrame()
        
        sales_df['date'] = pd.to_datetime(sales_df['date'])
        if not purchases_df.empty:
            purchases_df['date'] = pd.to_datetime(purchases_df['date'])
        
        # Calculate metrics
        total_revenue = sales_df['amount'].sum()
        total_cost = purchases_df['amount'].sum() if not purchases_df.empty else 0
        total_profit = total_revenue - total_cost
        
        # Get forecast
        future = self.forecast_model.make_future_dataframe(periods=7)
        forecast = self.forecast_model.predict(future.tail(7))
        forecast_total = forecast['yhat'].sum()
        
        # Get anomalies
        anomalies = self._detect_current_anomalies()
        
        return {
            "total_revenue": float(total_revenue),
            "total_cost": float(total_cost),
            "total_profit": float(total_profit),
            "profit_margin": float(total_profit / total_revenue * 100) if total_revenue > 0 else 0,
            "total_days": len(sales_df['date'].unique()),
            "avg_daily_profit": float(total_profit / len(sales_df['date'].unique())) if len(sales_df['date'].unique()) > 0 else 0,
            "forecast_total": float(forecast_total),
            "forecast_avg": float(forecast_total / 7),
            "anomalies": anomalies
        }
    
    def _detect_current_anomalies(self):
        """Detect anomalies in current data"""
        try:
            with open("sales.json", "r") as f:
                sales_data = json.load(f)
            with open("purchases.json", "r") as f:
                purchases_data = json.load(f)
            
            sales_df = pd.DataFrame(sales_data)
            purchases_df = pd.DataFrame(purchases_data) if purchases_data else pd.DataFrame()
            
            sales_df['date'] = pd.to_datetime(sales_df['date'])
            if not purchases_df.empty:
                purchases_df['date'] = pd.to_datetime(purchases_df['date'])
            
            # Calculate daily profits
            revenue = sales_df.groupby('date')['amount'].sum().reset_index()
            if not purchases_df.empty:
                costs = purchases_df.groupby('date')['amount'].sum().reset_index()
                profit_df = revenue.merge(costs, on='date', how='left', suffixes=('_rev', '_cost')).fillna({'amount_cost': 0})
                profit_df['profit'] = profit_df['amount_rev'] - profit_df['amount_cost']
            else:
                profit_df = revenue.copy()
                profit_df['profit'] = profit_df['amount']
            
            # Feature engineering
            profit_df['profit_delta'] = profit_df['profit'].diff().fillna(0.0)
            profit_df['profit_pct_change'] = (profit_df['profit_delta'] / 
                                            profit_df['profit'].shift(1).replace(0, 1) * 100).fillna(0.0)
            profit_df['profit_roll_mean'] = profit_df['profit'].rolling(3).mean().fillna(profit_df['profit'])
            profit_df['profit_roll_std'] = profit_df['profit'].rolling(3).std().fillna(1.0)
            profit_df['z_score'] = ((profit_df['profit'] - profit_df['profit_roll_mean']) / 
                                   profit_df['profit_roll_std'].replace(0, 1))
            
            features = profit_df[['profit', 'profit_delta', 'profit_pct_change', 'z_score']].fillna(0.0)
            anomaly_flags = self.anomaly_model.predict(features)
            
            anomaly_count = sum([1 for flag in anomaly_flags if flag == -1])
            return f"{anomaly_count} anomalies detected in {len(anomaly_flags)} days"
            
        except:
            return "No anomaly data available"
    
    def _generate_rule_based_response(self, query, data):
        """Generate response when AI API is not available"""
        query_lower = query.lower()
        
        if "profit" in query_lower:
            return f"Your current profit is Rs.{data['total_profit']:,.2f} with a {data['profit_margin']:.1f}% margin. Forecast shows Rs.{data['forecast_total']:,.2f} profit in next 7 days."
        
        elif "forecast" in query_lower or "predict" in query_lower:
            return f"AI predicts Rs.{data['forecast_total']:,.2f} total profit over next 7 days (Rs.{data['forecast_avg']:,.2f} daily average)."
        
        elif "anomaly" in query_lower or "unusual" in query_lower:
            return f"Anomaly analysis: {data['anomalies']}. Your business patterns appear normal."
        
        else:
            return f"Business Summary: Rs.{data['total_revenue']:,.2f} revenue, Rs.{data['total_profit']:,.2f} profit ({data['profit_margin']:.1f}% margin). Forecast: Rs.{data['forecast_total']:,.2f} in next 7 days."
    
    def _get_ai_recommendations(self, data):
        """Generate AI-powered recommendations"""
        recommendations = []
        
        if data['profit_margin'] > 60:
            recommendations.append("[EXCELLENT] Profit margin! Consider expanding inventory or marketing.")
        elif data['profit_margin'] > 30:
            recommendations.append("[GOOD] Profit margin. Focus on scaling operations.")
        else:
            recommendations.append("[WARNING] Low profit margin. Review pricing and costs.")
        
        if data['forecast_avg'] > data['avg_daily_profit']:
            recommendations.append("[GROWTH] Positive trend predicted. Prepare for increased demand.")
        else:
            recommendations.append("[DECLINE] Declining trend. Consider promotional strategies.")
        
        return recommendations

def chat_with_ai_assistant(query, openai_key=None):
    """Main function to chat with AI assistant"""
    assistant = AITextileAssistant(openai_key)
    return assistant.analyze_business_with_ai(query)

# Example usage
if __name__ == "__main__":
    # Test AI assistant
    queries = [
        "How is my business performing?",
        "What's the profit forecast for next week?",
        "Are there any unusual patterns in my sales?",
        "Should I increase my inventory?"
    ]
    
    for query in queries:
        print(f"\nUser: {query}")
        response = chat_with_ai_assistant(query)
        print(f"AI: {response['ai_analysis']}")
        print(f"Recommendations: {response['recommendations']}")