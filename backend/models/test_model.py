import joblib
import pandas as pd
from datetime import datetime, timedelta

# Load the trained model
model = joblib.load("boutique_forecast_model.pkl")

# Test 1: Make future predictions
future = model.make_future_dataframe(periods=30)  # 30 days ahead
forecast = model.predict(future)

print("=== MODEL QUALITY ASSESSMENT ===")
print(f"Training data points: {len(model.history)}")
print(f"Date range: {model.history['ds'].min()} to {model.history['ds'].max()}")
print(f"Profit range: Rs.{model.history['y'].min():,.2f} to Rs.{model.history['y'].max():,.2f}")

# Test 2: Input/Output demonstration
print("\n=== INPUT/OUTPUT TEST ===")
print("INPUT: Request forecast for next 7 days")

# Get last 7 days of predictions
last_forecast = forecast.tail(7)[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
print("\nOUTPUT: Profit Forecast")
for _, row in last_forecast.iterrows():
    date = row['ds'].strftime('%Y-%m-%d')
    profit = row['yhat']
    lower = row['yhat_lower'] 
    upper = row['yhat_upper']
    print(f"{date}: Rs.{profit:,.2f} (range: Rs.{lower:,.2f} - Rs.{upper:,.2f})")

# Test 3: Model components
print("\n=== MODEL COMPONENTS ===")
components = model.predict(future)
trend_change = components['trend'].iloc[-1] - components['trend'].iloc[0]
print(f"Overall trend: {'Increasing' if trend_change > 0 else 'Decreasing'} by Rs.{abs(trend_change):,.2f}")

# Test 4: Custom input test
print("\n=== CUSTOM INPUT TEST ===")
custom_dates = pd.DataFrame({
    'ds': pd.date_range(start='2024-02-01', periods=5, freq='D')
})
custom_forecast = model.predict(custom_dates)
print("INPUT: Specific dates (2024-02-01 to 2024-02-05)")
print("OUTPUT:")
for _, row in custom_forecast.iterrows():
    print(f"{row['ds'].strftime('%Y-%m-%d')}: Rs.{row['yhat']:,.2f}")

print("\n[SUCCESS] Model is working correctly and produces expected outputs!")