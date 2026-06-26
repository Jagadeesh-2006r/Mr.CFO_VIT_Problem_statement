import joblib
import pandas as pd
import numpy as np
from data_manager import get_current_data

def predict_with_current_data(request_type, params=None):
    """
    Make predictions using current real data in JSON files
    
    Args:
        request_type: 'forecast' or 'anomaly'
        params: Additional parameters (periods for forecast, etc.)
    
    Returns:
        Prediction results based on current real data
    """
    
    # Get current real data
    current_data = get_current_data()
    
    if not current_data['sales'] and not current_data['purchases']:
        return {"status": "error", "message": "No data available. Please add sales/purchase records first."}
    
    if request_type == 'forecast':
        return _forecast_from_current_data(current_data, params)
    elif request_type == 'anomaly':
        return _detect_anomaly_from_current_data(current_data)
    else:
        return {"status": "error", "message": "Invalid request type"}

def _forecast_from_current_data(data, params):
    """Generate forecast using current real data"""
    try:
        model = joblib.load("boutique_forecast_model.pkl")
        
        # Process current data
        sales_df = pd.DataFrame(data['sales'])
        purchases_df = pd.DataFrame(data['purchases'])
        
        if sales_df.empty:
            return {"status": "error", "message": "No sales data available"}
        
        sales_df['date'] = pd.to_datetime(sales_df['date'])
        purchases_df['date'] = pd.to_datetime(purchases_df['date']) if not purchases_df.empty else pd.DataFrame()
        
        # Calculate daily profits
        revenue = sales_df.groupby('date')['amount'].sum().reset_index()
        revenue.columns = ['ds', 'revenue']
        
        if not purchases_df.empty:
            costs = purchases_df.groupby('date')['amount'].sum().reset_index()
            costs.columns = ['ds', 'cost']
            profit_df = revenue.merge(costs, on='ds', how='left').fillna({'cost': 0})
        else:
            profit_df = revenue.copy()
            profit_df['cost'] = 0
        
        profit_df['y'] = profit_df['revenue'] - profit_df['cost']
        
        # Make future predictions
        periods = params.get('periods', 7) if params else 7
        future = model.make_future_dataframe(periods=periods)
        forecast = model.predict(future.tail(periods))
        
        results = []
        for _, row in forecast.iterrows():
            results.append({
                'date': row['ds'].strftime('%Y-%m-%d'),
                'predicted_profit': round(row['yhat'], 2),
                'lower_bound': round(row['yhat_lower'], 2),
                'upper_bound': round(row['yhat_upper'], 2)
            })
        
        return {
            'status': 'success',
            'data_points_used': len(profit_df),
            'predictions': results,
            'total_predicted_profit': sum([r['predicted_profit'] for r in results])
        }
        
    except Exception as e:
        return {'status': 'error', 'message': f'Forecast error: {str(e)}'}

def _detect_anomaly_from_current_data(data):
    """Detect anomalies using current real data"""
    try:
        model = joblib.load("advanced_anomaly_model.pkl")
        
        # Process current data
        sales_df = pd.DataFrame(data['sales'])
        purchases_df = pd.DataFrame(data['purchases'])
        
        if sales_df.empty:
            return {"status": "error", "message": "No sales data available"}
        
        sales_df['date'] = pd.to_datetime(sales_df['date'])
        purchases_df['date'] = pd.to_datetime(purchases_df['date']) if not purchases_df.empty else pd.DataFrame()
        
        # Calculate daily profits
        revenue = sales_df.groupby('date')['amount'].sum().reset_index()
        
        if not purchases_df.empty:
            costs = purchases_df.groupby('date')['amount'].sum().reset_index()
            profit_df = revenue.merge(costs, on='date', how='left', suffixes=('_rev', '_cost')).fillna({'amount_cost': 0})
            profit_df['profit'] = profit_df['amount_rev'] - profit_df['amount_cost']
        else:
            profit_df = revenue.copy()
            profit_df['profit'] = profit_df['amount']
        
        profit_df = profit_df.sort_values('date')
        
        # Feature engineering
        profit_df['profit_delta'] = profit_df['profit'].diff().fillna(0.0)
        profit_df['profit_pct_change'] = (profit_df['profit_delta'] / 
                                        profit_df['profit'].shift(1).replace(0, 1) * 100).fillna(0.0)
        
        # Rolling statistics
        profit_df['profit_roll_mean'] = profit_df['profit'].rolling(3).mean().fillna(profit_df['profit'])
        profit_df['profit_roll_std'] = profit_df['profit'].rolling(3).std().fillna(1.0)
        profit_df['z_score'] = ((profit_df['profit'] - profit_df['profit_roll_mean']) / 
                               profit_df['profit_roll_std'].replace(0, 1))
        
        # Prepare features
        features = profit_df[['profit', 'profit_delta', 'profit_pct_change', 'z_score']].fillna(0.0)
        
        # Predict anomalies
        anomaly_flags = model.predict(features)
        
        results = []
        for i, (_, row) in enumerate(profit_df.iterrows()):
            is_anomaly = anomaly_flags[i] == -1
            
            if is_anomaly:
                if row['profit_delta'] > 0 and row['z_score'] > 2:
                    anomaly_type = "Sudden Profit Surge"
                elif row['profit_delta'] < 0 and row['z_score'] < -2:
                    anomaly_type = "Sudden Loss Spike"
                else:
                    anomaly_type = "Unusual Pattern"
            else:
                anomaly_type = "Normal"
            
            results.append({
                'date': row['date'].strftime('%Y-%m-%d'),
                'profit': round(row['profit'], 2),
                'anomaly_type': anomaly_type,
                'is_anomaly': bool(is_anomaly),
                'z_score': round(float(row['z_score']), 2)
            })
        
        anomaly_count = sum([1 for r in results if r['is_anomaly']])
        
        return {
            'status': 'success',
            'data_points_used': len(results),
            'anomalies_detected': anomaly_count,
            'anomaly_rate': round(anomaly_count / len(results) * 100, 2) if results else 0,
            'daily_results': results
        }
        
    except Exception as e:
        return {'status': 'error', 'message': f'Anomaly detection error: {str(e)}'}

# Example usage
if __name__ == "__main__":
    # This would use real data from JSON files
    result = predict_with_current_data('forecast', {'periods': 3})
    print("Forecast with real data:", result)