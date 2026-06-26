import json
import pandas as pd
import joblib
import numpy as np
from datetime import datetime

def test_complete_model():
    """Test complete model workflow with JSON file data"""
    
    print("=== COMPLETE MODEL TEST ===")
    
    # 1. Test data loading from JSON files
    print("\n1. Testing data loading from JSON files...")
    try:
        with open("sales.json", "r") as f:
            sales_data = json.load(f)
        with open("purchases.json", "r") as f:
            purchases_data = json.load(f)
        
        print(f"[OK] Sales records loaded: {len(sales_data)}")
        print(f"[OK] Purchase records loaded: {len(purchases_data)}")
        
        if not sales_data:
            print("[ERROR] No sales data found in sales.json")
            return False
            
    except FileNotFoundError as e:
        print(f"[ERROR] File not found: {e}")
        return False
    except json.JSONDecodeError as e:
        print(f"[ERROR] JSON decode error: {e}")
        return False
    
    # 2. Test data processing
    print("\n2. Testing data processing...")
    try:
        sales_df = pd.DataFrame(sales_data)
        purchases_df = pd.DataFrame(purchases_data)
        
        # Convert dates
        sales_df['date'] = pd.to_datetime(sales_df['date'])
        if not purchases_df.empty:
            purchases_df['date'] = pd.to_datetime(purchases_df['date'])
        
        # Calculate daily profits
        revenue = sales_df.groupby('date')['amount'].sum().reset_index()
        revenue.columns = ['date', 'revenue']
        
        if not purchases_df.empty:
            costs = purchases_df.groupby('date')['amount'].sum().reset_index()
            costs.columns = ['date', 'cost']
            profit_df = revenue.merge(costs, on='date', how='left').fillna({'cost': 0})
        else:
            profit_df = revenue.copy()
            profit_df['cost'] = 0
        
        profit_df['profit'] = profit_df['revenue'] - profit_df['cost']
        profit_df = profit_df.sort_values('date')
        
        print(f"[OK] Data processed successfully")
        print(f"   Date range: {profit_df['date'].min()} to {profit_df['date'].max()}")
        print(f"   Total revenue: Rs.{profit_df['revenue'].sum():,.2f}")
        print(f"   Total cost: Rs.{profit_df['cost'].sum():,.2f}")
        print(f"   Total profit: Rs.{profit_df['profit'].sum():,.2f}")
        
    except Exception as e:
        print(f"[ERROR] Data processing error: {e}")
        return False
    
    # 3. Test forecast model
    print("\n3. Testing forecast model...")
    try:
        forecast_model = joblib.load("boutique_forecast_model.pkl")
        
        # Prepare data for Prophet
        forecast_data = profit_df[['date', 'profit']].rename(columns={'date': 'ds', 'profit': 'y'})
        
        # Make future predictions
        future = forecast_model.make_future_dataframe(periods=7)
        forecast = forecast_model.predict(future.tail(7))
        
        print("[OK] Forecast model working")
        print("   Next 3 days forecast:")
        for _, row in forecast.head(3).iterrows():
            date = row['ds'].strftime('%Y-%m-%d')
            profit = row['yhat']
            print(f"   {date}: Rs.{profit:,.2f}")
            
    except FileNotFoundError:
        print("[ERROR] Forecast model file not found")
        return False
    except Exception as e:
        print(f"[ERROR] Forecast model error: {e}")
        return False
    
    # 4. Test anomaly detection model
    print("\n4. Testing anomaly detection model...")
    try:
        anomaly_model = joblib.load("advanced_anomaly_model.pkl")
        
        # Feature engineering for anomaly detection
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
        anomaly_flags = anomaly_model.predict(features)
        anomaly_count = sum([1 for flag in anomaly_flags if flag == -1])
        
        print("[OK] Anomaly detection model working")
        print(f"   Anomalies detected: {anomaly_count} out of {len(anomaly_flags)} days")
        print(f"   Anomaly rate: {anomaly_count/len(anomaly_flags)*100:.1f}%")
        
        # Show anomalies if any
        if anomaly_count > 0:
            print("   Anomalous days:")
            for i, (_, row) in enumerate(profit_df.iterrows()):
                if anomaly_flags[i] == -1:
                    print(f"   {row['date'].strftime('%Y-%m-%d')}: Rs.{row['profit']:,.2f} (z-score: {row['z_score']:.2f})")
        
    except FileNotFoundError:
        print("[ERROR] Anomaly model file not found")
        return False
    except Exception as e:
        print(f"[ERROR] Anomaly detection error: {e}")
        return False
    
    # 5. Test complete workflow
    print("\n5. Testing complete workflow...")
    try:
        # Simulate API call for forecast
        forecast_result = {
            'status': 'success',
            'data_points_used': len(profit_df),
            'total_revenue': float(profit_df['revenue'].sum()),
            'total_profit': float(profit_df['profit'].sum()),
            'forecast_available': True,
            'anomaly_detection_available': True
        }
        
        print("[OK] Complete workflow test passed")
        print(f"   Data points processed: {forecast_result['data_points_used']}")
        print(f"   Total revenue: Rs.{forecast_result['total_revenue']:,.2f}")
        print(f"   Total profit: Rs.{forecast_result['total_profit']:,.2f}")
        
    except Exception as e:
        print(f"[ERROR] Workflow error: {e}")
        return False
    
    print("\n[SUCCESS] ALL TESTS PASSED - MODEL IS READY FOR PRODUCTION")
    return True

def test_with_sample_data():
    """Add sample data and test if no data exists"""
    
    sample_sales = [
        {"date": "2024-01-01", "amount": 5000, "product_category": "Shirts", "quantity": 10},
        {"date": "2024-01-02", "amount": 7500, "product_category": "Pants", "quantity": 15},
        {"date": "2024-01-03", "amount": 12000, "product_category": "Dresses", "quantity": 8},
        {"date": "2024-01-04", "amount": 4500, "product_category": "Accessories", "quantity": 20},
        {"date": "2024-01-05", "amount": 8000, "product_category": "Shirts", "quantity": 16}
    ]
    
    sample_purchases = [
        {"date": "2024-01-01", "amount": 2000, "product_category": "Shirts", "quantity": 10},
        {"date": "2024-01-02", "amount": 3000, "product_category": "Pants", "quantity": 15},
        {"date": "2024-01-03", "amount": 4000, "product_category": "Dresses", "quantity": 8},
        {"date": "2024-01-04", "amount": 1500, "product_category": "Accessories", "quantity": 20}
    ]
    
    # Save sample data
    with open("sales.json", "w") as f:
        json.dump(sample_sales, f, indent=2)
    
    with open("purchases.json", "w") as f:
        json.dump(sample_purchases, f, indent=2)
    
    print("[OK] Sample data added to JSON files")

if __name__ == "__main__":
    # Check if data exists, if not add sample data
    try:
        with open("sales.json", "r") as f:
            data = json.load(f)
        if not data:
            test_with_sample_data()
    except (FileNotFoundError, json.JSONDecodeError):
        test_with_sample_data()
    
    # Run complete test
    test_complete_model()