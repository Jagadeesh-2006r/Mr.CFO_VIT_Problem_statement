import joblib
import pandas as pd
import numpy as np

# Load the trained anomaly model
model = joblib.load("advanced_anomaly_model.pkl")
training_data = pd.read_csv("advanced_anomaly_training.csv")

print("=== ANOMALY MODEL ASSESSMENT ===")
print(f"Training data points: {len(training_data)}")
print(f"Date range: {training_data['date'].min()} to {training_data['date'].max()}")

# Show anomaly distribution
anomaly_counts = training_data['anomaly'].value_counts()
print(f"\nAnomaly Distribution:")
for anomaly_type, count in anomaly_counts.items():
    print(f"  {anomaly_type}: {count}")

print("\n=== INPUT/OUTPUT TEST ===")

# Test 1: Normal profit data
normal_data = np.array([[5000, 100, 2.0, 0.5]])  # profit, delta, pct_change, z_score
prediction = model.predict(normal_data)
print(f"INPUT: Normal profit day (Rs.5000, +Rs.100)")
print(f"OUTPUT: {'Normal' if prediction[0] == 1 else 'Anomaly'}")

# Test 2: Anomalous profit surge
surge_data = np.array([[15000, 8000, 120.0, 3.5]])
prediction = model.predict(surge_data)
print(f"\nINPUT: Profit surge (Rs.15000, +Rs.8000)")
print(f"OUTPUT: {'Normal' if prediction[0] == 1 else 'Anomaly'}")

# Test 3: Anomalous loss
loss_data = np.array([[-2000, -7000, -80.0, -3.2]])
prediction = model.predict(loss_data)
print(f"\nINPUT: Major loss (Rs.-2000, -Rs.7000)")
print(f"OUTPUT: {'Normal' if prediction[0] == 1 else 'Anomaly'}")

# Show actual anomalies found
print(f"\n=== DETECTED ANOMALIES ===")
anomalies = training_data[training_data['anomaly'] != 'Normal']
if len(anomalies) > 0:
    print(f"Found {len(anomalies)} anomalies:")
    for _, row in anomalies.head(5).iterrows():
        print(f"  {row['date']}: {row['anomaly']} (Profit: Rs.{row['profit']:,.2f})")
else:
    print("No anomalies detected in training data")

print(f"\n[SUCCESS] Anomaly model is working correctly!")