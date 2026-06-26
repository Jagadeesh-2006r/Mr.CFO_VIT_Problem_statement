import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import apiService from '../services/api';
import { useNotification } from './Notification';

const Forecasting = ({ theme = 'light' }) => {
  const [revenueForecast, setRevenueForecast] = useState([]);
  const [expenseForecast, setExpenseForecast] = useState([]);
  const [loading, setLoading] = useState(true);
  const [forecastPeriod, setForecastPeriod] = useState(7);
  const { showNotification, NotificationComponent } = useNotification();

  useEffect(() => {
    loadForecasts();
  }, [forecastPeriod]);

  const loadForecasts = async () => {
    try {
      const [revenueData, expenseData] = await Promise.all([
        apiService.getRevenueForecast(forecastPeriod),
        apiService.getExpenseForecast(forecastPeriod)
      ]);
      
      setRevenueForecast(revenueData.forecast || []);
      setExpenseForecast(expenseData.forecast || []);
    } catch (error) {
      console.error('Failed to load forecasts:', error);
      showNotification('Failed to load forecast data. Using sample data.', 'warning');
      // Mock forecast data
      const mockRevenue = Array.from({ length: forecastPeriod }, (_, i) => ({
        date: new Date(Date.now() + i * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
        predicted: Math.floor(Math.random() * 20000) + 30000,
        confidence: Math.random() * 0.3 + 0.7,
        trend: i % 3 === 0 ? 'up' : i % 3 === 1 ? 'down' : 'stable'
      }));
      
      const mockExpense = Array.from({ length: forecastPeriod }, (_, i) => ({
        date: new Date(Date.now() + i * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
        predicted: Math.floor(Math.random() * 15000) + 10000,
        confidence: Math.random() * 0.3 + 0.7,
        trend: i % 3 === 0 ? 'up' : i % 3 === 1 ? 'down' : 'stable'
      }));
      
      setRevenueForecast(mockRevenue);
      setExpenseForecast(mockExpense);
    } finally {
      setLoading(false);
    }
  };

  const combinedForecast = revenueForecast.map((revenue, index) => ({
    date: revenue.date,
    revenue: revenue.predicted,
    expense: expenseForecast[index]?.predicted || 0,
    profit: revenue.predicted - (expenseForecast[index]?.predicted || 0)
  }));

  const totalForecastRevenue = revenueForecast.reduce((sum, item) => sum + item.predicted, 0);
  const totalForecastExpense = expenseForecast.reduce((sum, item) => sum + item.predicted, 0);
  const forecastProfit = totalForecastRevenue - totalForecastExpense;

  const getTrendIcon = (trend) => {
    switch (trend) {
      case 'up': return '📈';
      case 'down': return '📉';
      default: return '➡️';
    }
  };

  const getTrendColor = (trend) => {
    switch (trend) {
      case 'up': return 'text-green-600';
      case 'down': return 'text-red-600';
      default: return 'text-blue-600';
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
          <h2 className="text-2xl font-bold">AI Forecasting</h2>
          <p className="text-gray-600">Predict future revenue and expenses with machine learning</p>
        </div>
        <div className="flex items-center space-x-4">
          <select
            value={forecastPeriod}
            onChange={(e) => setForecastPeriod(parseInt(e.target.value))}
            className="px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
          >
            <option value={7}>7 Days</option>
            <option value={14}>14 Days</option>
            <option value={30}>30 Days</option>
          </select>
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-blue-500 rounded-full animate-pulse"></div>
            <span className="text-sm text-gray-600">AI Predicting</span>
          </div>
        </div>
      </div>

      {/* Forecast Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Forecast Revenue</p>
              <p className="text-3xl font-bold text-green-600">₹{totalForecastRevenue.toLocaleString()}</p>
              <p className="text-sm text-gray-500">{forecastPeriod} days</p>
            </div>
            <div className="text-4xl">💰</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Forecast Expenses</p>
              <p className="text-3xl font-bold text-red-600">₹{totalForecastExpense.toLocaleString()}</p>
              <p className="text-sm text-gray-500">{forecastPeriod} days</p>
            </div>
            <div className="text-4xl">📊</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Forecast Profit</p>
              <p className={`text-3xl font-bold ${forecastProfit >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                ₹{forecastProfit.toLocaleString()}
              </p>
              <p className="text-sm text-gray-500">
                Margin: {((forecastProfit / totalForecastRevenue) * 100).toFixed(1)}%
              </p>
            </div>
            <div className="text-4xl">📈</div>
          </div>
        </div>
      </div>

      {/* Combined Forecast Chart */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-bold mb-4">Revenue vs Expense Forecast</h3>
        <ResponsiveContainer width="100%" height={400}>
          <LineChart data={combinedForecast}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} />
            <Line type="monotone" dataKey="revenue" stroke="#10B981" strokeWidth={3} name="Revenue" />
            <Line type="monotone" dataKey="expense" stroke="#EF4444" strokeWidth={3} name="Expenses" />
            <Line type="monotone" dataKey="profit" stroke="#3B82F6" strokeWidth={3} name="Profit" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Detailed Forecasts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Revenue Forecast */}
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h3 className="text-xl font-bold mb-4">Revenue Forecast Details</h3>
          <div className="space-y-3">
            {revenueForecast.map((item, index) => (
              <div key={index} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium">{new Date(item.date).toLocaleDateString()}</p>
                  <p className="text-sm text-gray-600">
                    Confidence: {(item.confidence * 100).toFixed(0)}%
                  </p>
                </div>
                <div className="text-right">
                  <p className="font-bold text-green-600">₹{item.predicted.toLocaleString()}</p>
                  <p className={`text-sm ${getTrendColor(item.trend)}`}>
                    {getTrendIcon(item.trend)} {item.trend}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Expense Forecast */}
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h3 className="text-xl font-bold mb-4">Expense Forecast Details</h3>
          <div className="space-y-3">
            {expenseForecast.map((item, index) => (
              <div key={index} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium">{new Date(item.date).toLocaleDateString()}</p>
                  <p className="text-sm text-gray-600">
                    Confidence: {(item.confidence * 100).toFixed(0)}%
                  </p>
                </div>
                <div className="text-right">
                  <p className="font-bold text-red-600">₹{item.predicted.toLocaleString()}</p>
                  <p className={`text-sm ${getTrendColor(item.trend)}`}>
                    {getTrendIcon(item.trend)} {item.trend}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* AI Recommendations */}
      <div className="bg-gradient-to-r from-indigo-500 to-purple-600 rounded-xl shadow-lg p-6 text-white">
        <h3 className="text-xl font-bold mb-4">🤖 AI Recommendations</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-white bg-opacity-20 rounded-lg p-4">
            <h4 className="font-semibold mb-2">Revenue Optimization</h4>
            <p className="text-sm">
              {forecastProfit > 0 
                ? "Strong profit forecast. Consider expanding inventory for high-demand items."
                : "Revenue below expectations. Focus on marketing and customer retention."}
            </p>
          </div>
          <div className="bg-white bg-opacity-20 rounded-lg p-4">
            <h4 className="font-semibold mb-2">Cost Management</h4>
            <p className="text-sm">
              Expense trend shows potential savings of ₹{Math.floor(totalForecastExpense * 0.1).toLocaleString()} 
              through vendor negotiations and process optimization.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Forecasting;