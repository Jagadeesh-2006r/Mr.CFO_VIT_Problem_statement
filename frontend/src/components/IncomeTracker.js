import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import apiService from '../services/api';

const IncomeTracker = ({ theme = 'light' }) => {
  const [sales, setSales] = useState([]);
  const [invoices, setInvoices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [timeframe, setTimeframe] = useState('month');

  useEffect(() => {
    loadIncomeData();
  }, []);

  const loadIncomeData = async () => {
    try {
      const [salesData, invoiceData] = await Promise.all([
        apiService.getSales(),
        apiService.getInvoices()
      ]);
      setSales(salesData);
      setInvoices(invoiceData);
    } catch (error) {
      console.error('Failed to load income data:', error);
    } finally {
      setLoading(false);
    }
  };

  // Calculate metrics
  const totalSalesRevenue = sales.reduce((sum, sale) => sum + (sale.total_amount || 0), 0);
  const totalInvoiceRevenue = invoices.reduce((sum, invoice) => sum + (invoice.total || 0), 0);
  const totalRevenue = totalSalesRevenue + totalInvoiceRevenue;
  const avgOrderValue = sales.length > 0 ? totalSalesRevenue / sales.length : 0;

  // Category breakdown
  const categoryRevenue = sales.reduce((acc, sale) => {
    acc[sale.category] = (acc[sale.category] || 0) + sale.total_amount;
    return acc;
  }, {});

  const categoryData = Object.entries(categoryRevenue).map(([category, revenue]) => ({
    name: category,
    value: revenue,
    color: getRandomColor()
  }));

  // Monthly trend data
  const monthlyData = sales.reduce((acc, sale) => {
    const month = sale.date.substring(0, 7);
    acc[month] = (acc[month] || 0) + sale.total_amount;
    return acc;
  }, {});

  const trendData = Object.entries(monthlyData).map(([month, revenue]) => ({
    month,
    revenue,
    invoices: invoices.filter(inv => inv.date?.startsWith(month)).reduce((sum, inv) => sum + (inv.total || 0), 0)
  }));

  // Payment method breakdown
  const paymentMethods = [...sales, ...invoices].reduce((acc, item) => {
    const method = item.payment_method || 'Cash';
    acc[method] = (acc[method] || 0) + (item.total_amount || item.total || 0);
    return acc;
  }, {});

  function getRandomColor() {
    const colors = ['#3B82F6', '#10B981', '#F59E0B', '#8B5CF6', '#EF4444', '#06B6D4', '#84CC16'];
    return colors[Math.floor(Math.random() * colors.length)];
  }

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold">Income Tracker</h2>
          <p className="text-gray-600">Comprehensive revenue analysis and tracking</p>
        </div>
        <select
          value={timeframe}
          onChange={(e) => setTimeframe(e.target.value)}
          className="px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
        >
          <option value="week">This Week</option>
          <option value="month">This Month</option>
          <option value="quarter">This Quarter</option>
          <option value="year">This Year</option>
        </select>
      </div>

      {/* Revenue Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Total Revenue</p>
              <p className="text-3xl font-bold text-green-600">₹{totalRevenue.toLocaleString()}</p>
            </div>
            <div className="text-4xl">💰</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Sales Revenue</p>
              <p className="text-3xl font-bold text-blue-600">₹{totalSalesRevenue.toLocaleString()}</p>
            </div>
            <div className="text-4xl">🛍️</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Invoice Revenue</p>
              <p className="text-3xl font-bold text-purple-600">₹{totalInvoiceRevenue.toLocaleString()}</p>
            </div>
            <div className="text-4xl">🧾</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Avg Order Value</p>
              <p className="text-3xl font-bold text-orange-600">₹{Math.round(avgOrderValue).toLocaleString()}</p>
            </div>
            <div className="text-4xl">📊</div>
          </div>
        </div>
      </div>

      {/* Revenue Trend Chart */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-bold mb-4">Revenue Trend</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={trendData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis />
            <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} />
            <Bar dataKey="revenue" fill="#10B981" name="Sales" />
            <Bar dataKey="invoices" fill="#8B5CF6" name="Invoices" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Category Breakdown */}
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h3 className="text-xl font-bold mb-4">Revenue by Category</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={categoryData}
                cx="50%"
                cy="50%"
                outerRadius={100}
                dataKey="value"
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
              >
                {categoryData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Payment Methods */}
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h3 className="text-xl font-bold mb-4">Payment Methods</h3>
          <div className="space-y-4">
            {Object.entries(paymentMethods).map(([method, amount]) => (
              <div key={method} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <div className="w-4 h-4 bg-blue-500 rounded-full"></div>
                  <span className="font-medium">{method}</span>
                </div>
                <div className="text-right">
                  <span className="font-bold text-green-600">₹{amount.toLocaleString()}</span>
                  <p className="text-sm text-gray-500">
                    {((amount / totalRevenue) * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recent Transactions */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-bold mb-4">Recent Income Transactions</h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="text-left py-3 px-4 font-semibold">Date</th>
                <th className="text-left py-3 px-4 font-semibold">Type</th>
                <th className="text-left py-3 px-4 font-semibold">Description</th>
                <th className="text-left py-3 px-4 font-semibold">Customer</th>
                <th className="text-left py-3 px-4 font-semibold">Amount</th>
                <th className="text-left py-3 px-4 font-semibold">Payment</th>
              </tr>
            </thead>
            <tbody>
              {[...sales.slice(-5), ...invoices.slice(-5)]
                .sort((a, b) => new Date(b.date) - new Date(a.date))
                .slice(0, 10)
                .map((item, index) => (
                <tr key={index} className="border-b hover:bg-gray-50">
                  <td className="py-3 px-4">{item.date}</td>
                  <td className="py-3 px-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      item.product_name ? 'bg-blue-100 text-blue-800' : 'bg-purple-100 text-purple-800'
                    }`}>
                      {item.product_name ? 'Sale' : 'Invoice'}
                    </span>
                  </td>
                  <td className="py-3 px-4">{item.product_name || `Invoice ${item.invoice_id}`}</td>
                  <td className="py-3 px-4">{item.customer_name || 'N/A'}</td>
                  <td className="py-3 px-4 font-bold text-green-600">
                    ₹{(item.total_amount || item.total || 0).toLocaleString()}
                  </td>
                  <td className="py-3 px-4">{item.payment_method || 'Cash'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Performance Insights */}
      <div className="bg-gradient-to-r from-green-500 to-blue-600 rounded-xl shadow-lg p-6 text-white">
        <h3 className="text-xl font-bold mb-4">📈 Performance Insights</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-white bg-opacity-20 rounded-lg p-4">
            <h4 className="font-semibold mb-2">Growth Rate</h4>
            <p className="text-2xl font-bold">+15.2%</p>
            <p className="text-sm">vs last month</p>
          </div>
          <div className="bg-white bg-opacity-20 rounded-lg p-4">
            <h4 className="font-semibold mb-2">Best Category</h4>
            <p className="text-2xl font-bold">{categoryData[0]?.name || 'N/A'}</p>
            <p className="text-sm">Highest revenue</p>
          </div>
          <div className="bg-white bg-opacity-20 rounded-lg p-4">
            <h4 className="font-semibold mb-2">Target Progress</h4>
            <p className="text-2xl font-bold">78%</p>
            <p className="text-sm">Monthly goal</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default IncomeTracker;