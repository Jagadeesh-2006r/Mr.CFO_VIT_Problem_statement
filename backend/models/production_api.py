#!/usr/bin/env python3
"""
Production ML Models API
Serves trained ML models for predictions
"""

import os
import sys
import json
import joblib
import pandas as pd
import numpy as np
from datetime import datetime
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

class MLModelsAPI:
    def __init__(self):
        self.models = {}
        self.model_dir = os.path.dirname(os.path.abspath(__file__))
        self.load_models()
    
    def load_models(self):
        """Load all available ML models"""
        try:
            # Load anomaly detection model
            anomaly_path = os.path.join(self.model_dir, 'advanced_anomaly_model.pkl')
            if os.path.exists(anomaly_path):
                self.models['anomaly'] = joblib.load(anomaly_path)
                print(f"Loaded anomaly detection model")
            
            # Load forecast model
            forecast_path = os.path.join(self.model_dir, 'boutique_forecast_model.pkl')
            if os.path.exists(forecast_path):
                self.models['forecast'] = joblib.load(forecast_path)
                print(f"Loaded forecast model")
                
        except Exception as e:
            print(f"Error loading models: {e}")
    
    def predict_anomaly(self, data):
        """Predict anomalies in business data"""
        try:
            if 'anomaly' not in self.models:
                return {'error': 'Anomaly model not available'}
            
            # Process input data
            if isinstance(data, list):
                df = pd.DataFrame({'profit': data})
            else:
                df = pd.DataFrame(data)
            
            # Feature engineering
            if 'profit' in df.columns:
                df['profit_delta'] = df['profit'].diff().fillna(0)
                df['profit_pct_change'] = df['profit'].pct_change().fillna(0)
                df['z_score'] = (df['profit'] - df['profit'].mean()) / df['profit'].std()
                
                features = df[['profit', 'profit_delta', 'profit_pct_change', 'z_score']].fillna(0)
                predictions = self.models['anomaly'].predict(features)
                
                results = []
                for i, pred in enumerate(predictions):
                    results.append({
                        'index': i,
                        'is_anomaly': bool(pred == -1),
                        'profit': float(df.iloc[i]['profit']),
                        'anomaly_score': float(pred)
                    })
                
                return {
                    'status': 'success',
                    'predictions': results,
                    'anomaly_count': sum(1 for r in results if r['is_anomaly'])
                }
            else:
                return {'error': 'Invalid data format - profit column required'}
                
        except Exception as e:
            return {'error': f'Prediction failed: {str(e)}'}
    
    def predict_forecast(self, data):
        """Generate business forecasts"""
        try:
            if 'forecast' not in self.models:
                return {'error': 'Forecast model not available'}
            
            # Simple forecast based on historical data
            if isinstance(data, list):
                values = data
            else:
                values = data.get('values', [])
            
            if len(values) < 3:
                return {'error': 'Insufficient data for forecasting'}
            
            # Calculate trend and generate forecast
            recent_avg = np.mean(values[-3:])
            overall_avg = np.mean(values)
            trend = (recent_avg - overall_avg) / overall_avg if overall_avg != 0 else 0
            
            # Generate next 7 days forecast
            forecast_values = []
            last_value = values[-1]
            
            for i in range(7):
                next_value = last_value * (1 + trend * 0.1)  # Apply trend
                forecast_values.append(float(next_value))
                last_value = next_value
            
            return {
                'status': 'success',
                'forecast': forecast_values,
                'trend': float(trend),
                'confidence': min(85, max(60, 100 - abs(trend) * 100))
            }
            
        except Exception as e:
            return {'error': f'Forecast failed: {str(e)}'}

# Initialize ML API
ml_api = MLModelsAPI()

@app.route('/api/ml/status')
def status():
    """Get ML API status"""
    return jsonify({
        'status': 'running',
        'models_loaded': list(ml_api.models.keys()),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/ml/predict/anomaly', methods=['POST'])
def predict_anomaly():
    """Predict anomalies"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        result = ml_api.predict_anomaly(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ml/predict/forecast', methods=['POST'])
def predict_forecast():
    """Generate forecast"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        result = ml_api.predict_forecast(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ml/models')
def list_models():
    """List available models"""
    return jsonify({
        'models': list(ml_api.models.keys()),
        'model_info': {
            'anomaly': 'Detects unusual patterns in business data',
            'forecast': 'Predicts future business trends'
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5004))
    print(f"ML Models API starting on port {port}")
    app.run(host='0.0.0.0', port=port, debug=False)