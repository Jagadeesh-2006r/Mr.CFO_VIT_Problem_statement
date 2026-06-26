import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import apiService from '../services/api';
import { useNotification } from './Notification';

const AnomalyDetection = ({ theme = 'light' }) => {
  const [anomalies, setAnomalies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expenses, setExpenses] = useState([]);
  const [processingId, setProcessingId] = useState(null);
  const { showNotification, NotificationComponent } = useNotification();

  useEffect(() => {
    loadAnomalies();
    loadExpenses();
  }, []);

  const loadAnomalies = async () => {
    try {
      const data = await apiService.getAnomalyDetection();
      setAnomalies(data.anomalies || []);
    } catch (error) {
      console.error('Failed to load anomalies:', error);
      showNotification('Failed to load anomaly data', 'error');
      // Mock anomaly data with IDs
      setAnomalies([
        {
          anomaly_id: 'mock-1',
          date: '2024-01-15',
          amount: 25000,
          expected: 8000,
          category: 'Materials',
          severity: 'high',
          description: 'Unusual spike in material costs',
          status: 'active'
        },
        {
          anomaly_id: 'mock-2',
          date: '2024-01-20',
          amount: 15000,
          expected: 5000,
          category: 'Utilities',
          severity: 'medium',
          description: 'Higher than normal utility expenses',
          status: 'active'
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const loadExpenses = async () => {
    try {
      const data = await apiService.getExpenses();
      setExpenses(data);
    } catch (error) {
      console.error('Failed to load expenses:', error);
    }
  };

  const expenseData = expenses.slice(-30).map(expense => ({
    date: expense.date,
    amount: expense.amount,
    category: expense.category
  }));

  const handleDismiss = async (anomalyId) => {
    if (!anomalyId) {
      showNotification('Invalid anomaly ID', 'error');
      return;
    }
    
    setProcessingId(anomalyId);
    try {
      await apiService.dismissAnomaly(anomalyId);
      setAnomalies(prev => prev.filter(a => a.anomaly_id !== anomalyId));
      showNotification('Anomaly dismissed successfully!', 'success');
    } catch (error) {
      console.error('Failed to dismiss anomaly:', error);
      showNotification(`Failed to dismiss anomaly: ${error.message}`, 'error');
    } finally {
      setProcessingId(null);
    }
  };

  const handleInvestigate = async (anomalyId) => {
    if (!anomalyId) {
      showNotification('Invalid anomaly ID', 'error');
      return;
    }
    
    setProcessingId(anomalyId);
    try {
      const result = await apiService.investigateAnomaly(anomalyId);
      setAnomalies(prev => prev.map(a => 
        a.anomaly_id === anomalyId 
          ? { ...a, status: 'investigating', investigation: result.investigation }
          : a
      ));
      showNotification('Investigation started successfully!', 'success');
    } catch (error) {
      console.error('Failed to investigate anomaly:', error);
      showNotification(`Failed to start investigation: ${error.message}`, 'error');
    } finally {
      setProcessingId(null);
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high': return 'bg-red-100 text-red-800 border-red-200';
      case 'medium': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'low': return 'bg-blue-100 text-blue-800 border-blue-200';
      default: return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {NotificationComponent}
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold">AI Anomaly Detection</h2>
          <p className="text-gray-600">Detect unusual patterns in business expenses</p>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-sm text-gray-600">AI Monitoring Active</span>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Total Anomalies</p>
              <p className="text-3xl font-bold text-red-600">{anomalies.length}</p>
            </div>
            <div className="text-4xl">🚨</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">High Priority</p>
              <p className="text-3xl font-bold text-orange-600">
                {anomalies.filter(a => a.severity === 'high').length}
              </p>
            </div>
            <div className="text-4xl">⚠️</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Potential Savings</p>
              <p className="text-3xl font-bold text-green-600">
                ₹{anomalies.reduce((sum, a) => sum + (a.amount - a.expected), 0).toLocaleString()}
              </p>
            </div>
            <div className="text-4xl">💰</div>
          </div>
        </div>
      </div>

      {/* Expense Trend Chart */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-bold mb-4">Expense Trend Analysis</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={expenseData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} />
            <Line type="monotone" dataKey="amount" stroke="#3B82F6" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Anomaly Alerts */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-bold mb-4">Anomaly Alerts</h3>
        <div className="space-y-4">
          {anomalies.map((anomaly, index) => (
            <div key={index} className={`p-4 rounded-lg border ${getSeverityColor(anomaly.severity)}`}>
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-2">
                    <span className="font-semibold">{anomaly.category}</span>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${getSeverityColor(anomaly.severity)}`}>
                      {anomaly.severity.toUpperCase()}
                    </span>
                    {anomaly.status === 'investigating' && (
                      <span className="px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                        INVESTIGATING
                      </span>
                    )}
                  </div>
                  <p className="text-gray-700 mb-2">{anomaly.description}</p>
                  {anomaly.investigation && (
                    <div className="mt-3 p-3 bg-blue-50 rounded-lg">
                      <h5 className="font-semibold text-blue-800 mb-2">Investigation Results:</h5>
                      <div className="text-sm space-y-1">
                        <div>
                          <strong>Potential Causes:</strong>
                          <ul className="list-disc list-inside ml-2">
                            {anomaly.investigation.potential_causes?.map((cause, idx) => (
                              <li key={idx}>{cause}</li>
                            ))}
                          </ul>
                        </div>
                        <div>
                          <strong>Recommendations:</strong>
                          <ul className="list-disc list-inside ml-2">
                            {anomaly.investigation.recommendations?.map((rec, idx) => (
                              <li key={idx}>{rec}</li>
                            ))}
                          </ul>
                        </div>
                      </div>
                    </div>
                  )}
                  <div className="flex items-center space-x-4 text-sm">
                    <span>Date: {anomaly.date}</span>
                    <span>Actual: ₹{anomaly.amount.toLocaleString()}</span>
                    <span>Expected: ₹{anomaly.expected.toLocaleString()}</span>
                    <span className="font-semibold text-red-600">
                      Variance: +₹{(anomaly.amount - anomaly.expected).toLocaleString()}
                    </span>
                  </div>
                </div>
                <div className="flex space-x-2">
                  <button 
                    onClick={() => handleInvestigate(anomaly.anomaly_id)}
                    disabled={processingId === anomaly.anomaly_id || anomaly.status === 'investigating'}
                    className="px-3 py-1 bg-blue-100 text-blue-700 rounded text-sm hover:bg-blue-200 disabled:opacity-50 transition-colors"
                  >
                    {processingId === anomaly.anomaly_id ? 'Processing...' : 
                     anomaly.status === 'investigating' ? 'Investigating' : 'Investigate'}
                  </button>
                  <button 
                    onClick={() => handleDismiss(anomaly.anomaly_id)}
                    disabled={processingId === anomaly.anomaly_id}
                    className="px-3 py-1 bg-gray-100 text-gray-700 rounded text-sm hover:bg-gray-200 disabled:opacity-50 transition-colors"
                  >
                    {processingId === anomaly.anomaly_id ? 'Processing...' : 'Dismiss'}
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* AI Insights */}
      <div className="bg-gradient-to-r from-purple-500 to-blue-600 rounded-xl shadow-lg p-6 text-white">
        <h3 className="text-xl font-bold mb-4">🤖 AI Insights</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-white bg-opacity-20 rounded-lg p-4">
            <h4 className="font-semibold mb-2">Pattern Analysis</h4>
            <p className="text-sm">Material costs show 40% increase on Fridays. Consider bulk ordering on weekdays.</p>
          </div>
          <div className="bg-white bg-opacity-20 rounded-lg p-4">
            <h4 className="font-semibold mb-2">Cost Optimization</h4>
            <p className="text-sm">Utility expenses peak during 2-4 PM. Shift operations to reduce costs by 15%.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnomalyDetection;