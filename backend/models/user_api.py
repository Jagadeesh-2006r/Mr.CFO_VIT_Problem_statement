from flask import Flask, request, jsonify
from flask_cors import CORS
from data_manager import add_sale_record, add_purchase_record, get_current_data, clear_data
from realtime_predictor import predict_with_current_data
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

@app.route('/api/user/status')
def user_status():
    """Get user API status"""
    return jsonify({
        'status': 'running',
        'service': 'User ML API',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/user/sale', methods=['POST'])
def add_sale():
    """Add new sale record"""
    try:
        data = request.get_json()
        result = add_sale_record(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/user/purchase', methods=['POST'])
def add_purchase():
    """Add new purchase record"""
    try:
        data = request.get_json()
        result = add_purchase_record(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/user/forecast', methods=['GET', 'POST'])
def get_forecast():
    """Get profit forecast"""
    try:
        if request.method == 'POST':
            params = request.get_json() or {'periods': 7}
        else:
            params = {'periods': int(request.args.get('periods', 7))}
        
        result = predict_with_current_data('forecast', params)
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/user/anomaly', methods=['GET'])
def detect_anomaly():
    """Detect anomalies"""
    try:
        result = predict_with_current_data('anomaly')
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/user/data', methods=['GET'])
def get_data():
    """Get current data"""
    try:
        result = get_current_data()
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/user/clear', methods=['DELETE'])
def clear_all_data():
    """Clear all data"""
    try:
        result = clear_data()
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5008))
    print(f"User ML API starting on port {port}")
    app.run(debug=False, host='0.0.0.0', port=port)