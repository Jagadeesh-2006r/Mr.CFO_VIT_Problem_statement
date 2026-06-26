from flask import Flask, request, jsonify
from flask_cors import CORS
from predict_forecast import predict_profit_forecast
from predict_anomaly import detect_anomaly
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

@app.route('/api/interface/status')
def interface_status():
    """Get API interface status"""
    return jsonify({
        'status': 'running',
        'service': 'ML Interface API',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/interface/forecast', methods=['POST'])
def forecast_endpoint():
    """Forecast endpoint"""
    try:
        user_data = request.get_json()
        result = predict_profit_forecast(user_data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/interface/anomaly', methods=['POST'])
def anomaly_endpoint():
    """Anomaly detection endpoint"""
    try:
        user_data = request.get_json()
        result = detect_anomaly(user_data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

# Example API usage
if __name__ == "__main__":
    print("=== FORECAST EXAMPLE ===")
    forecast_request = {'periods': 3}
    forecast_result = process_user_request('forecast', forecast_request)
    print(json.dumps(forecast_result, indent=2))
    
    print("\n=== ANOMALY DETECTION EXAMPLE ===")
    anomaly_request = [6000, 6200, 18000, 5800, 6100, -1500, 6300]
    anomaly_result = process_user_request('anomaly', anomaly_request)
    print(json.dumps(anomaly_result, indent=2))