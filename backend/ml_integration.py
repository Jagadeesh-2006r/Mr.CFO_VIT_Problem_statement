import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'textile_cfo_ml'))

from textile_cfo_ml.ai_ml_backend import AITextileMLBackend
from textile_cfo_ml.realtime_predictor import predict_with_current_data
import json
from datetime import datetime
from decimal import Decimal

class TextileMLIntegration:
    """Integration layer between AWS backend and ML models"""
    
    def __init__(self):
        self.ml_backend = AITextileMLBackend()
    
    def get_ai_forecast(self, user_id, periods=7):
        """Get AI-powered forecast for user"""
        try:
            # Convert DynamoDB data to JSON format for ML models
            user_data = self._prepare_ml_data(user_id)
            
            # Get AI forecast
            forecast_result = self.ml_backend.ai_forecast_prediction(periods)
            
            return {
                'status': 'success',
                'ai_forecast': forecast_result,
                'data_points_used': len(user_data.get('sales', [])),
                'model_type': 'Prophet + RandomForest Ensemble'
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def get_ai_anomaly_detection(self, user_id):
        """Get AI anomaly detection for user"""
        try:
            user_data = self._prepare_ml_data(user_id)
            anomaly_result = self.ml_backend.ai_anomaly_detection()
            
            return {
                'status': 'success',
                'anomaly_analysis': anomaly_result,
                'risk_level': self._assess_risk_level(anomaly_result),
                'model_type': 'IsolationForest + Enhanced Features'
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def _prepare_ml_data(self, user_id):
        """Convert AWS DynamoDB data to ML model format"""
        # This would fetch data from DynamoDB and convert to JSON format
        # that the ML models expect (sales.json, purchases.json format)
        
        # Placeholder - in real implementation, fetch from DynamoDB
        return {
            'sales': [],
            'purchases': []
        }
    
    def _assess_risk_level(self, anomaly_result):
        """Assess business risk level based on anomalies"""
        if anomaly_result.get('anomalies_detected', 0) > 3:
            return 'HIGH'
        elif anomaly_result.get('anomalies_detected', 0) > 1:
            return 'MEDIUM'
        else:
            return 'LOW'

# Integration functions for AWS backend
def get_ml_forecast(user_id, periods=7):
    """Get ML forecast for AWS backend"""
    ml_integration = TextileMLIntegration()
    return ml_integration.get_ai_forecast(user_id, periods)

def get_ml_anomaly_detection(user_id):
    """Get ML anomaly detection for AWS backend"""
    ml_integration = TextileMLIntegration()
    return ml_integration.get_ai_anomaly_detection(user_id)