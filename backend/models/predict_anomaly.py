import joblib
import pandas as pd
import numpy as np

def detect_anomaly(input_data):
    """
    Detect anomalies in user-provided profit data
    
    Args:
        input_data: dict or list with profit data
        Format: {'sales': [...], 'purchases': [...]} or daily profit values
    
    Returns:
        dict with anomaly detection results
    """
    try:
        # Load trained model
        model = joblib.load("advanced_anomaly_model.pkl")
        
        if isinstance(input_data, dict) and 'sales' in input_data:
            # Process sales/purchase data
            sales_df = pd.DataFrame(input_data['sales'])
            purchases_df = pd.DataFrame(input_data['purchases'])
            
            # Calculate daily profits
            sales_df['date'] = pd.to_datetime(sales_df['date'])
            purchases_df['date'] = pd.to_datetime(purchases_df['date'])
            
            revenue = sales_df.groupby('date')['amount'].sum()
            costs = purchases_df.groupby('date')['amount'].sum()
            
            profit_data = revenue.subtract(costs, fill_value=0).reset_index()
            profit_data.columns = ['date', 'profit']
            
        elif isinstance(input_data, list):
            # Direct profit values
            profit_data = pd.DataFrame({
                'date': pd.date_range(start='2024-01-01', periods=len(input_data)),
                'profit': input_data
            })
        else:
            return {'status': 'error', 'message': 'Invalid input format'}
        
        # Feature engineering
        profit_data = profit_data.sort_values('date')
        profit_data['profit_delta'] = profit_data['profit'].diff().fillna(0.0)
        profit_data['profit_pct_change'] = (profit_data['profit_delta'] / 
                                          profit_data['profit'].shift(1).replace(0, 1) * 100).fillna(0.0)
        
        # Rolling statistics
        profit_data['profit_roll_mean'] = profit_data['profit'].rolling(3).mean().fillna(profit_data['profit'])
        profit_data['profit_roll_std'] = profit_data['profit'].rolling(3).std().fillna(1.0)
        profit_data['z_score'] = ((profit_data['profit'] - profit_data['profit_roll_mean']) / 
                                 profit_data['profit_roll_std'].replace(0, 1))
        
        # Prepare features for model
        features = profit_data[['profit', 'profit_delta', 'profit_pct_change', 'z_score']].fillna(0.0)
        
        # Predict anomalies
        anomaly_flags = model.predict(features)
        
        # Label anomalies
        results = []
        for i, (_, row) in enumerate(profit_data.iterrows()):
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
            'total_days': len(results),
            'anomalies_detected': anomaly_count,
            'anomaly_rate': round(anomaly_count / len(results) * 100, 2),
            'daily_results': results
        }
        
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

# Example usage
if __name__ == "__main__":
    # Test with user profit data
    user_profit_data = [5000, 5200, 15000, 4800, 5100, -2000, 5300]  # Daily profits
    
    result = detect_anomaly(user_profit_data)
    print("Anomaly Detection Result:", result)