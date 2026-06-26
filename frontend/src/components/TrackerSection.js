import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell } from 'recharts';
import apiService from '../services/api';

const TrackerSection = ({ theme = 'light' }) => {
  const [filterType, setFilterType] = useState('month');
  const [selectedPeriod, setSelectedPeriod] = useState('2024-01');
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);

  const monthlyData = [
    { period: '2024-01', income: 75000, expenses: 45000, profit: 30000, details: 'January 2024 - Strong performance' },
    { period: '2023-12', income: 68000, expenses: 42000, profit: 26000, details: 'December 2023 - Holiday season' },
    { period: '2023-11', income: 72000, expenses: 38000, profit: 34000, details: 'November 2023 - Peak sales' },
    { period: '2023-10', income: 65000, expenses: 40000, profit: 25000, details: 'October 2023 - Steady growth' }
  ];

  const dailyData = [
    { period: '2024-01-15', income: 3200, expenses: 1500, profit: 1700, details: 'Monday - Good start' },
    { period: '2024-01-16', income: 4300, expenses: 2000, profit: 2300, details: 'Tuesday - High sales' },
    { period: '2024-01-17', income: 3600, expenses: 1800, profit: 1800, details: 'Wednesday - Steady' },
    { period: '2024-01-18', income: 2800, expenses: 2200, profit: 600, details: 'Thursday - Higher expenses' },
    { period: '2024-01-19', income: 5100, expenses: 1900, profit: 3200, details: 'Friday - Excellent day' },
    { period: '2024-01-20', income: 4200, expenses: 1600, profit: 2600, details: 'Saturday - Weekend boost' },
    { period: '2024-01-21', income: 3800, expenses: 1400, profit: 2400, details: 'Sunday - Consistent' },
    { period: '2024-01-22', income: 3500, expenses: 1700, profit: 1800, details: 'Monday - Week start' }
  ];

  const yearlyData = [
    { period: '2024', income: 850000, expenses: 520000, profit: 330000, details: '2024 - Record year' },
    { period: '2023', income: 780000, expenses: 480000, profit: 300000, details: '2023 - Solid growth' },
    { period: '2022', income: 720000, expenses: 450000, profit: 270000, details: '2022 - Recovery year' },
    { period: '2021', income: 650000, expenses: 420000, profit: 230000, details: '2021 - Challenging year' }
  ];

  const expenseBreakdown = [
    { name: 'Materials', value: 15000, color: '#3B82F6' },
    { name: 'Payroll', value: 45000, color: '#10B981' },
    { name: 'Utilities', value: 3500, color: '#F59E0B' },
    { name: 'Maintenance', value: 8000, color: '#8B5CF6' },
    { name: 'Logistics', value: 2500, color: '#EF4444' }
  ];

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const data = await apiService.getDashboard();
      setDashboardData(data);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getCurrentData = () => {
    switch (filterType) {
      case 'day': return dailyData;
      case 'year': return yearlyData;
      default: return monthlyData;
    }
  };

  const currentData = getCurrentData();
  const currentPeriodData = currentData.find(d => d.period === selectedPeriod) || currentData[0];

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Loading analytics...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl shadow-lg p-6 border border-gray-100`}>
        <div className="flex flex-col lg:flex-row justify-between items-start lg:items-center mb-8 space-y-6 lg:space-y-0">
          <h2 className={`text-2xl font-bold ${theme === 'dark' ? 'text-white' : 'text-gray-800'}`}>Financial Tracker</h2>
          
          <div className="flex flex-col sm:flex-row space-y-3 sm:space-y-0 sm:space-x-4">
            <div className="flex bg-white rounded-xl shadow-md p-1 border border-gray-200">
              {['day', 'month', 'year'].map((type) => (
                <button
                  key={type}
                  onClick={() => setFilterType(type)}
                  className={`px-4 py-2 rounded-lg font-medium transition-all duration-300 capitalize ${
                    filterType === type
                      ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white shadow-lg'
                      : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
                  }`}
                >
                  {type === 'day' ? '📅 Daily' : type === 'month' ? '📊 Monthly' : '📈 Yearly'}
                </button>
              ))}
            </div>
            
            <div className="relative">
              <select
                value={selectedPeriod}
                onChange={(e) => setSelectedPeriod(e.target.value)}
                className="appearance-none bg-white border border-gray-200 rounded-xl px-4 py-3 pr-10 shadow-md focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-300 font-medium text-gray-700"
              >
                {currentData.map(item => (
                  <option key={item.period} value={item.period}>
                    {filterType === 'day' ? new Date(item.period).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) :
                     filterType === 'month' ? new Date(item.period + '-01').toLocaleDateString('en-US', { month: 'long', year: 'numeric' }) :
                     item.period}
                  </option>
                ))}
              </select>
              <div className="absolute inset-y-0 right-0 flex items-center px-3 pointer-events-none">
                <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-gradient-to-r from-green-400 to-green-600 rounded-xl p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-green-100">Total Income</p>
                <p className="text-3xl font-bold">₹{currentPeriodData.income.toLocaleString()}</p>
                <p className="text-green-200 text-sm mt-1">{currentPeriodData.details}</p>
              </div>
              <div className="text-4xl">💰</div>
            </div>
          </div>
          
          <div className="bg-gradient-to-r from-red-400 to-red-600 rounded-xl p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-red-100">Total Expenses</p>
                <p className="text-3xl font-bold">₹{currentPeriodData.expenses.toLocaleString()}</p>
                <p className="text-red-200 text-sm mt-1">{filterType} expenses</p>
              </div>
              <div className="text-4xl">📊</div>
            </div>
          </div>
          
          <div className="bg-gradient-to-r from-blue-400 to-blue-600 rounded-xl p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-blue-100">Net Profit</p>
                <p className="text-3xl font-bold">₹{currentPeriodData.profit.toLocaleString()}</p>
                <p className="text-blue-200 text-sm mt-1">Margin: {((currentPeriodData.profit/currentPeriodData.income)*100).toFixed(1)}%</p>
              </div>
              <div className="text-4xl">📈</div>
            </div>
          </div>
        </div>
        
        <div className="mb-8">
          <h4 className={`text-lg font-semibold mb-4 ${theme === 'dark' ? 'text-white' : 'text-gray-800'}`}>Detailed {filterType.charAt(0).toUpperCase() + filterType.slice(1)} Breakdown</h4>
          <div className="overflow-x-auto">
            <table className="w-full table-auto">
              <thead>
                <tr className={`${theme === 'dark' ? 'bg-gray-700' : 'bg-gray-50'} border-b`}>
                  <th className={`text-left py-3 px-4 font-semibold ${theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}`}>Period</th>
                  <th className={`text-left py-3 px-4 font-semibold ${theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}`}>Income</th>
                  <th className={`text-left py-3 px-4 font-semibold ${theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}`}>Expenses</th>
                  <th className={`text-left py-3 px-4 font-semibold ${theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}`}>Profit</th>
                  <th className={`text-left py-3 px-4 font-semibold ${theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}`}>Details</th>
                </tr>
              </thead>
              <tbody>
                {currentData.map((item, index) => (
                  <tr key={index} className={`border-b ${theme === 'dark' ? 'hover:bg-gray-700' : 'hover:bg-gray-50'} transition-colors`}>
                    <td className={`py-3 px-4 font-medium ${theme === 'dark' ? 'text-gray-300' : 'text-gray-800'}`}>
                      {filterType === 'day' ? new Date(item.period).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) :
                       filterType === 'month' ? new Date(item.period + '-01').toLocaleDateString('en-US', { month: 'long', year: 'numeric' }) :
                       item.period}
                    </td>
                    <td className="py-3 px-4 text-green-600 font-semibold">₹{item.income.toLocaleString()}</td>
                    <td className="py-3 px-4 text-red-600 font-semibold">₹{item.expenses.toLocaleString()}</td>
                    <td className="py-3 px-4 text-blue-600 font-semibold">₹{item.profit.toLocaleString()}</td>
                    <td className={`py-3 px-4 text-sm ${theme === 'dark' ? 'text-gray-400' : 'text-gray-600'}`}>{item.details}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl shadow-lg p-6 border border-gray-100`}>
          <h3 className={`text-xl font-bold ${theme === 'dark' ? 'text-white' : 'text-gray-800'} mb-4`}>Income vs Expenses Trend</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={currentData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="period" />
              <YAxis />
              <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} />
              <Bar dataKey="income" fill="#10B981" name="Income" />
              <Bar dataKey="expenses" fill="#EF4444" name="Expenses" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl shadow-lg p-6 border border-gray-100`}>
          <h3 className={`text-xl font-bold ${theme === 'dark' ? 'text-white' : 'text-gray-800'} mb-4`}>Profit Trend</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={currentData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="period" />
              <YAxis />
              <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} />
              <Line type="monotone" dataKey="profit" stroke="#3B82F6" strokeWidth={3} name="Profit" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl shadow-lg p-6 border border-gray-100`}>
          <h3 className={`text-xl font-bold ${theme === 'dark' ? 'text-white' : 'text-gray-800'} mb-4`}>Expense Breakdown</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={expenseBreakdown}
                cx="50%"
                cy="50%"
                outerRadius={100}
                fill="#8884d8"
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

        <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl shadow-lg p-6 border border-gray-100`}>
          <h3 className={`text-xl font-bold ${theme === 'dark' ? 'text-white' : 'text-gray-800'} mb-4`}>Financial Summary</h3>
          <div className="space-y-4">
            {expenseBreakdown.map((item, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <div className="w-4 h-4 rounded-full" style={{ backgroundColor: item.color }}></div>
                  <span className="font-medium text-gray-700">{item.name}</span>
                </div>
                <span className="font-bold text-gray-800">₹{item.value.toLocaleString()}</span>
              </div>
            ))}
            <div className="border-t pt-4 mt-4">
              <div className="flex justify-between items-center text-lg font-bold">
                <span>Total Expenses:</span>
                <span className="text-red-600">₹{expenseBreakdown.reduce((sum, item) => sum + item.value, 0).toLocaleString()}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TrackerSection;