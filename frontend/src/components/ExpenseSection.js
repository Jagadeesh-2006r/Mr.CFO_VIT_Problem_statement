import React, { useState, useEffect } from 'react';
import apiService from '../services/api';

const ExpenseSection = ({ theme = 'light' }) => {
  const [expenses, setExpenses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [newExpense, setNewExpense] = useState({
    description: '',
    amount: '',
    category: 'Materials',
    vendor: '',
    payment_method: 'Cash',
    date: new Date().toISOString().split('T')[0]
  });
  const [mockExpenses] = useState([
    {
      id: 'E001',
      description: 'Raw Materials - Cotton',
      amount: 15000,
      date: '2024-01-10',
      category: 'Materials',
      notes: 'High quality cotton for premium shirts',
      invoiceDetails: {
        vendor: 'Cotton Suppliers Ltd',
        invoiceNumber: 'INV-2024-001',
        items: [{ name: 'Premium Cotton', quantity: 100, unit: 'kg', rate: 150 }]
      }
    },
    {
      id: 'E002',
      description: 'Electricity Bill',
      amount: 3500,
      date: '2024-01-12',
      category: 'Utilities',
      notes: 'Monthly electricity charges for factory',
      invoiceDetails: {
        vendor: 'State Electricity Board',
        invoiceNumber: 'EB-2024-001',
        items: [{ name: 'Electricity Consumption', quantity: 500, unit: 'kWh', rate: 7 }]
      }
    },
    {
      id: 'E003',
      description: 'Staff Salaries',
      amount: 45000,
      date: '2024-01-15',
      category: 'Payroll',
      notes: 'Monthly salaries for 5 employees',
      invoiceDetails: {
        vendor: 'HTH Payroll',
        invoiceNumber: 'PAY-2024-001',
        items: [{ name: 'Employee Salaries', quantity: 5, unit: 'employees', rate: 9000 }]
      }
    },
    {
      id: 'E004',
      description: 'Machine Maintenance',
      amount: 8000,
      date: '2024-01-18',
      category: 'Maintenance',
      notes: 'Quarterly maintenance for sewing machines',
      invoiceDetails: {
        vendor: 'Machine Care Services',
        invoiceNumber: 'MCS-2024-001',
        items: [{ name: 'Sewing Machine Service', quantity: 4, unit: 'machines', rate: 2000 }]
      }
    },
    {
      id: 'E005',
      description: 'Transportation',
      amount: 2500,
      date: '2024-01-20',
      category: 'Logistics',
      notes: 'Delivery charges for customer orders',
      invoiceDetails: {
        vendor: 'Quick Transport',
        invoiceNumber: 'QT-2024-001',
        items: [{ name: 'Delivery Service', quantity: 10, unit: 'deliveries', rate: 250 }]
      }
    }
  ]);
  
  const [selectedExpense, setSelectedExpense] = useState(null);

  useEffect(() => {
    loadExpenses();
  }, []);

  const loadExpenses = async () => {
    try {
      const data = await apiService.getExpenses();
      if (data.length > 0) {
        setExpenses(data);
      } else {
        setExpenses(mockExpenses);
      }
    } catch (error) {
      console.error('Failed to load expenses:', error);
      setExpenses(mockExpenses);
    } finally {
      setLoading(false);
    }
  };

  const handleAddExpense = async (e) => {
    e.preventDefault();
    try {
      await apiService.addExpense({
        ...newExpense,
        amount: parseFloat(newExpense.amount)
      });
      setNewExpense({
        description: '',
        amount: '',
        category: 'Materials',
        vendor: '',
        payment_method: 'Cash',
        date: new Date().toISOString().split('T')[0]
      });
      setShowAddForm(false);
      loadExpenses();
    } catch (error) {
      console.error('Failed to add expense:', error);
    }
  };

  const totalExpenses = expenses.reduce((sum, expense) => sum + (expense.amount || 0), 0);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Loading expenses...</div>
      </div>
    );
  }

  const categoryColors = {
    'Materials': 'bg-blue-100 text-blue-800',
    'Utilities': 'bg-yellow-100 text-yellow-800',
    'Payroll': 'bg-green-100 text-green-800',
    'Maintenance': 'bg-purple-100 text-purple-800',
    'Logistics': 'bg-red-100 text-red-800'
  };

  return (
    <div className="space-y-6">
      <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl shadow-lg p-6 border border-gray-100`}>
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-gray-800">Expense Overview</h2>
          <div className="flex items-center space-x-4">
            <button
              onClick={() => setShowAddForm(true)}
              className="btn-primary"
            >
              + Add Expense
            </button>
            <div className="text-right">
              <p className="text-sm text-gray-600">Total Expenses</p>
              <p className="text-3xl font-bold text-red-600">₹{totalExpenses.toLocaleString()}</p>
            </div>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full table-auto">
            <thead>
              <tr className="bg-gray-50 border-b">
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Expense ID</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Description</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Category</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Date</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Amount</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Notes</th>
              </tr>
            </thead>
            <tbody>
              {expenses.map((expense) => (
                <tr key={expense.id} className="border-b hover:bg-gray-50 transition-colors">
                  <td className="py-3 px-4">
                    <button
                      onClick={() => setSelectedExpense(expense)}
                      className="font-semibold text-blue-600 hover:text-blue-800"
                    >
                      {expense.id}
                    </button>
                  </td>
                  <td className="py-3 px-4 text-gray-800">{expense.description}</td>
                  <td className="py-3 px-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      categoryColors[expense.category] || 'bg-gray-100 text-gray-800'
                    }`}>
                      {expense.category}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-gray-600">{expense.date}</td>
                  <td className="py-3 px-4 font-semibold text-red-600">₹{(expense.amount || 0).toLocaleString()}</td>
                  <td className="py-3 px-4 text-gray-600 max-w-xs truncate" title={expense.notes || expense.vendor}>
                    {expense.notes || expense.vendor || 'N/A'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {Object.entries(
          expenses.reduce((acc, expense) => {
            acc[expense.category] = (acc[expense.category] || 0) + expense.amount;
            return acc;
          }, {})
        ).map(([category, amount]) => (
          <div key={category} className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">{category}</p>
                <p className="text-2xl font-bold text-gray-800">₹{amount.toLocaleString()}</p>
              </div>
              <div className={`w-12 h-12 rounded-full flex items-center justify-center ${
                categoryColors[category] || 'bg-gray-100 text-gray-800'
              }`}>
                {category === 'Materials' && '🧵'}
                {category === 'Utilities' && '⚡'}
                {category === 'Payroll' && '👥'}
                {category === 'Maintenance' && '🔧'}
                {category === 'Logistics' && '🚚'}
              </div>
            </div>
          </div>
        ))}
      </div>
      
      {showAddForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-xl font-bold">Add New Expense</h3>
              <button
                onClick={() => setShowAddForm(false)}
                className="text-gray-500 hover:text-gray-700 text-2xl font-bold"
              >
                ×
              </button>
            </div>
            
            <form onSubmit={handleAddExpense} className="space-y-4">
              <input
                type="text"
                placeholder="Description"
                value={newExpense.description}
                onChange={(e) => setNewExpense({...newExpense, description: e.target.value})}
                className="w-full px-3 py-2 border rounded-lg"
                required
              />
              
              <input
                type="number"
                placeholder="Amount"
                value={newExpense.amount}
                onChange={(e) => setNewExpense({...newExpense, amount: e.target.value})}
                className="w-full px-3 py-2 border rounded-lg"
                required
              />
              
              <select
                value={newExpense.category}
                onChange={(e) => setNewExpense({...newExpense, category: e.target.value})}
                className="w-full px-3 py-2 border rounded-lg"
              >
                <option value="Materials">Materials</option>
                <option value="Utilities">Utilities</option>
                <option value="Payroll">Payroll</option>
                <option value="Maintenance">Maintenance</option>
                <option value="Logistics">Logistics</option>
              </select>
              
              <input
                type="text"
                placeholder="Vendor"
                value={newExpense.vendor}
                onChange={(e) => setNewExpense({...newExpense, vendor: e.target.value})}
                className="w-full px-3 py-2 border rounded-lg"
              />
              
              <input
                type="date"
                value={newExpense.date}
                onChange={(e) => setNewExpense({...newExpense, date: e.target.value})}
                className="w-full px-3 py-2 border rounded-lg"
              />
              
              <div className="flex space-x-3">
                <button
                  type="button"
                  onClick={() => setShowAddForm(false)}
                  className="btn-secondary flex-1"
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary flex-1">
                  Add Expense
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
      
      {selectedExpense && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-2xl font-bold text-gray-800">Invoice Details</h3>
                <button
                  onClick={() => setSelectedExpense(null)}
                  className="text-gray-500 hover:text-gray-700 text-2xl font-bold"
                >
                  ×
                </button>
              </div>
              
              <div className="grid grid-cols-2 gap-4 mb-6">
                <div>
                  <p className="text-sm text-gray-600">Expense ID</p>
                  <p className="font-semibold text-lg">{selectedExpense.id}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Vendor</p>
                  <p className="font-semibold text-lg">{selectedExpense.invoiceDetails.vendor}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Invoice Number</p>
                  <p className="font-semibold">{selectedExpense.invoiceDetails.invoiceNumber}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Date</p>
                  <p className="font-semibold">{selectedExpense.date}</p>
                </div>
              </div>
              
              <div className="mb-6">
                <h4 className="text-lg font-semibold mb-4">Items</h4>
                <table className="w-full table-auto">
                  <thead>
                    <tr className="bg-gray-50 border-b">
                      <th className="text-left py-2 px-3 font-semibold text-gray-700">Item</th>
                      <th className="text-left py-2 px-3 font-semibold text-gray-700">Qty</th>
                      <th className="text-left py-2 px-3 font-semibold text-gray-700">Unit</th>
                      <th className="text-left py-2 px-3 font-semibold text-gray-700">Rate</th>
                      <th className="text-left py-2 px-3 font-semibold text-gray-700">Total</th>
                    </tr>
                  </thead>
                  <tbody>
                    {selectedExpense.invoiceDetails.items.map((item, index) => (
                      <tr key={index} className="border-b">
                        <td className="py-2 px-3">{item.name}</td>
                        <td className="py-2 px-3">{item.quantity}</td>
                        <td className="py-2 px-3">{item.unit}</td>
                        <td className="py-2 px-3">₹{item.rate}</td>
                        <td className="py-2 px-3 font-semibold">₹{(item.quantity * item.rate).toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              
              <div className="border-t pt-4">
                <div className="flex justify-between items-center text-lg font-bold">
                  <span>Total Amount:</span>
                  <span className="text-red-600">₹{selectedExpense.amount.toLocaleString()}</span>
                </div>
                <p className="text-gray-600 mt-2">{selectedExpense.notes}</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ExpenseSection;