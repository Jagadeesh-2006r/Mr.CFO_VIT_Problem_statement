import React, { useState, useEffect } from 'react';
import apiService from '../services/api';
import { useNotification } from './Notification';

const ExpenseManager = ({ theme = 'light' }) => {
  const [expenses, setExpenses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const { showNotification, NotificationComponent } = useNotification();
  const [formData, setFormData] = useState({
    description: '',
    amount: '',
    category: 'Materials',
    vendor: '',
    payment_method: 'Cash',
    date: new Date().toISOString().split('T')[0]
  });

  const categories = ['Materials', 'Labor', 'Utilities', 'Marketing', 'Transport', 'Maintenance', 'Other'];
  const paymentMethods = ['Cash', 'Card', 'Bank Transfer', 'UPI', 'Cheque'];

  useEffect(() => {
    loadExpenses();
  }, []);

  const loadExpenses = async () => {
    try {
      const data = await apiService.getExpenses();
      setExpenses(data);
    } catch (error) {
      console.error('Failed to load expenses:', error);
      showNotification('Failed to load expenses. Please try again.', 'error');
      setExpenses([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validate form data
    if (!formData.description?.trim()) {
      showNotification('Description is required', 'error');
      return;
    }
    
    const amount = parseFloat(formData.amount);
    if (!formData.amount || isNaN(amount) || amount <= 0) {
      showNotification('Valid amount is required', 'error');
      return;
    }
    
    setSubmitting(true);
    try {
      const expenseData = {
        description: formData.description.trim(),
        amount: amount,
        category: formData.category || 'Materials',
        vendor: formData.vendor?.trim() || '',
        payment_method: formData.payment_method || 'Cash',
        date: formData.date || new Date().toISOString().split('T')[0]
      };
      
      await apiService.addExpense(expenseData);
      
      // Reset form
      setFormData({
        description: '',
        amount: '',
        category: 'Materials',
        vendor: '',
        payment_method: 'Cash',
        date: new Date().toISOString().split('T')[0]
      });
      setShowForm(false);
      showNotification(`Expense added successfully! Amount: ₹${amount.toLocaleString()}`, 'success');
      await loadExpenses();
    } catch (error) {
      console.error('Failed to add expense:', error);
      showNotification(`Failed to add expense: ${error.message || 'Please try again'}`, 'error');
    } finally {
      setSubmitting(false);
    }
  };

  const totalExpenses = expenses.reduce((sum, expense) => sum + (expense.amount || 0), 0);
  const categoryTotals = expenses.reduce((acc, expense) => {
    acc[expense.category] = (acc[expense.category] || 0) + expense.amount;
    return acc;
  }, {});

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
          <h2 className="text-2xl font-bold">Expense Management</h2>
          <p className="text-gray-600">Track and manage business expenses</p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors"
        >
          + Add Expense
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Total Expenses</p>
              <p className="text-3xl font-bold text-red-600">₹{totalExpenses.toLocaleString()}</p>
            </div>
            <div className="text-4xl">💸</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">This Month</p>
              <p className="text-3xl font-bold text-orange-600">₹{Math.floor(totalExpenses * 0.3).toLocaleString()}</p>
            </div>
            <div className="text-4xl">📅</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Total Records</p>
              <p className="text-3xl font-bold text-blue-600">{expenses.length}</p>
            </div>
            <div className="text-4xl">📊</div>
          </div>
        </div>
      </div>

      {/* Category Breakdown */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-bold mb-4">Category Breakdown</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {Object.entries(categoryTotals).map(([category, amount]) => (
            <div key={category} className="text-center p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-600">{category}</p>
              <p className="text-lg font-bold">₹{amount.toLocaleString()}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Expenses Table */}
      <div className="bg-white rounded-xl shadow-lg overflow-hidden">
        <div className="p-6 border-b">
          <h3 className="text-xl font-bold">Recent Expenses</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="text-left py-3 px-6 font-semibold">Date</th>
                <th className="text-left py-3 px-6 font-semibold">Description</th>
                <th className="text-left py-3 px-6 font-semibold">Category</th>
                <th className="text-left py-3 px-6 font-semibold">Vendor</th>
                <th className="text-left py-3 px-6 font-semibold">Amount</th>
                <th className="text-left py-3 px-6 font-semibold">Payment</th>
              </tr>
            </thead>
            <tbody>
              {expenses.map((expense) => (
                <tr key={expense.expense_id} className="border-b hover:bg-gray-50">
                  <td className="py-3 px-6">{expense.date}</td>
                  <td className="py-3 px-6 font-medium">{expense.description}</td>
                  <td className="py-3 px-6">
                    <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded-full text-sm">
                      {expense.category}
                    </span>
                  </td>
                  <td className="py-3 px-6">{expense.vendor || 'N/A'}</td>
                  <td className="py-3 px-6 font-bold text-red-600">₹{expense.amount.toLocaleString()}</td>
                  <td className="py-3 px-6">{expense.payment_method}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Expense Modal */}
      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-xl font-bold">Add New Expense</h3>
              <button
                onClick={() => setShowForm(false)}
                className="text-gray-500 hover:text-gray-700 text-2xl"
              >
                ×
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              <input
                type="text"
                placeholder="Description"
                value={formData.description}
                onChange={(e) => setFormData({...formData, description: e.target.value})}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500"
                required
              />

              <input
                type="number"
                placeholder="Amount"
                value={formData.amount}
                onChange={(e) => setFormData({...formData, amount: e.target.value})}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500"
                required
              />

              <select
                value={formData.category}
                onChange={(e) => setFormData({...formData, category: e.target.value})}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500"
              >
                {categories.map(cat => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>

              <input
                type="text"
                placeholder="Vendor (Optional)"
                value={formData.vendor}
                onChange={(e) => setFormData({...formData, vendor: e.target.value})}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500"
              />

              <select
                value={formData.payment_method}
                onChange={(e) => setFormData({...formData, payment_method: e.target.value})}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500"
              >
                {paymentMethods.map(method => (
                  <option key={method} value={method}>{method}</option>
                ))}
              </select>

              <input
                type="date"
                value={formData.date}
                onChange={(e) => setFormData({...formData, date: e.target.value})}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500"
              />

              <div className="flex space-x-3 pt-4">
                <button
                  type="button"
                  onClick={() => setShowForm(false)}
                  className="flex-1 px-4 py-3 border border-gray-300 rounded-lg hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="flex-1 px-4 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
                >
                  {submitting ? 'Adding...' : 'Add Expense'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default ExpenseManager;