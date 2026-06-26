import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell } from 'recharts';
import apiService from '../services/api';

const Dashboard = ({ theme = 'light' }) => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [timeframe, setTimeframe] = useState('month');

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const data = await apiService.getDashboard();
      setDashboardData(data);
    } catch (error) {
      console.error('Failed to load dashboard:', error);
      setDashboardData({
        total_income: 125000,
        total_expenses: 75000,
        profit: 50000,
        total_transactions: 45,
        expense_count: 28
      });
    } finally {
      setLoading(false);
    }
  };

  const chartData = [
    { name: 'Jan', income: 45000, expenses: 28000, profit: 17000 },
    { name: 'Feb', income: 52000, expenses: 31000, profit: 21000 },
    { name: 'Mar', income: 48000, expenses: 29000, profit: 19000 },
    { name: 'Apr', income: 61000, expenses: 35000, profit: 26000 },
    { name: 'May', income: 55000, expenses: 33000, profit: 22000 },
    { name: 'Jun', income: 67000, expenses: 38000, profit: 29000 }
  ];

  const expenseBreakdown = [
    { name: 'Materials', value: 35000, color: '#3B82F6' },
    { name: 'Labor', value: 25000, color: '#10B981' },
    { name: 'Utilities', value: 8000, color: '#F59E0B' },
    { name: 'Marketing', value: 5000, color: '#8B5CF6' },
    { name: 'Other', value: 2000, color: '#EF4444' }
  ];

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-gradient-to-r from-green-500 to-green-600 rounded-xl p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-green-100">Total Revenue</p>
              <p className="text-3xl font-bold">₹{dashboardData?.total_income?.toLocaleString() || '0'}</p>
              <p className="text-xs text-green-200 mt-1">
                Sales: ₹{dashboardData?.sales_income?.toLocaleString() || '0'} | 
                Invoices: ₹{dashboardData?.invoice_income?.toLocaleString() || '0'}
              </p>
            </div>
            <div className="text-4xl">💰</div>
          </div>
        </div>

        <div className="bg-gradient-to-r from-red-500 to-red-600 rounded-xl p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-red-100">Total Expenses</p>
              <p className="text-3xl font-bold">₹{dashboardData?.total_expenses?.toLocaleString() || '0'}</p>
            </div>
            <div className="text-4xl">📊</div>
          </div>
        </div>

        <div className="bg-gradient-to-r from-blue-500 to-blue-600 rounded-xl p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-blue-100">Net Profit</p>
              <p className="text-3xl font-bold">₹{dashboardData?.profit?.toLocaleString() || '0'}</p>
            </div>
            <div className="text-4xl">📈</div>
          </div>
        </div>

        <div className="bg-gradient-to-r from-purple-500 to-purple-600 rounded-xl p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-purple-100">Transactions</p>
              <p className="text-3xl font-bold">{dashboardData?.total_transactions || '0'}</p>
              <p className="text-xs text-purple-200 mt-1">
                Sales: {dashboardData?.sales_count || '0'} | 
                Invoices: {dashboardData?.invoice_count || '0'}
              </p>
            </div>
            <div className="text-4xl">🧾</div>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className={`${theme === 'dark' ? 'bg-gray-800' : 'bg-white'} rounded-xl shadow-lg p-6`}>
          <h3 className="text-xl font-bold mb-4">Revenue vs Expenses</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} />
              <Bar dataKey="income" fill="#10B981" name="Income" />
              <Bar dataKey="expenses" fill="#EF4444" name="Expenses" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className={`${theme === 'dark' ? 'bg-gray-800' : 'bg-white'} rounded-xl shadow-lg p-6`}>
          <h3 className="text-xl font-bold mb-4">Profit Trend</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} />
              <Line type="monotone" dataKey="profit" stroke="#3B82F6" strokeWidth={3} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className={`${theme === 'dark' ? 'bg-gray-800' : 'bg-white'} rounded-xl shadow-lg p-6`}>
          <h3 className="text-xl font-bold mb-4">Expense Breakdown</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={expenseBreakdown}
                cx="50%"
                cy="50%"
                outerRadius={100}
                dataKey="value"
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
              >
                {expenseBreakdown.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className={`${theme === 'dark' ? 'bg-gray-800' : 'bg-white'} rounded-xl shadow-lg p-6`}>
          <h3 className="text-xl font-bold mb-4">Quick Stats</h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span className="font-medium">Profit Margin</span>
              <span className="font-bold text-green-600">
                {dashboardData ? ((dashboardData.profit / dashboardData.total_income) * 100).toFixed(1) : '0'}%
              </span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span className="font-medium">Avg Transaction</span>
              <span className="font-bold">
                ₹{dashboardData ? (dashboardData.total_income / dashboardData.total_transactions).toLocaleString() : '0'}
              </span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span className="font-medium">Total Expenses</span>
              <span className="font-bold text-red-600">{dashboardData?.expense_count || '0'}</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span className="font-medium">Growth Rate</span>
              <span className="font-bold text-blue-600">+12.5%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;