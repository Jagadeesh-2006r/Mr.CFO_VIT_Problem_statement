import joblib
import pandas as pd
from datetime import datetime

def predict_profit_forecast(input_data):
    """
    Predict future profits using trained Prophet model
    
    Args:
        input_data: dict with 'start_date', 'end_date' or 'periods'
    
    Returns:
        dict with forecast results
    """
    try:
        # Load trained model
        model = joblib.load("boutique_forecast_model.pkl")
        
        if 'start_date' in input_data and 'end_date' in input_data:
            # Date range prediction
            dates = pd.date_range(
                start=input_data['start_date'], 
                end=input_data['end_date'], 
                freq='D'
            )
            future_df = pd.DataFrame({'ds': dates})
        else:
            # Period-based prediction
            periods = input_data.get('periods', 7)
            future_df = model.make_future_dataframe(periods=periods)
            future_df = future_df.tail(periods)  # Only future dates
        
        # Make predictions
        forecast = model.predict(future_df)
        
        # Format results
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
            'predictions': results,
            'total_predicted_profit': sum([r['predicted_profit'] for r in results])
        }
        
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

# Example usage
if __name__ == "__main__":
    # Test with user input
    user_input = {
        'periods': 5  # Next 5 days
    }
    
    result = predict_profit_forecast(user_input)
    print("Forecast Result:", result)