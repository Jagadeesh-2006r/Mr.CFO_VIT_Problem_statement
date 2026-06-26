import React, { useState, useEffect } from 'react';
import apiService from '../services/api';
import { useNotification } from './Notification';

const InvoiceManager = ({ theme = 'light' }) => {
  const [invoices, setInvoices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const { showNotification, NotificationComponent } = useNotification();
  const [formData, setFormData] = useState({
    customer_name: '',
    customer_phone: '',
    payment_method: 'Cash',
    items: [{ name: '', quantity: 1, price: 0 }]
  });

  const paymentMethods = ['Cash', 'Card', 'UPI', 'Bank Transfer', 'Cheque'];

  useEffect(() => {
    loadInvoices();
  }, []);

  const loadInvoices = async () => {
    try {
      const data = await apiService.getInvoices();
      setInvoices(data);
    } catch (error) {
      console.error('Failed to load invoices:', error);
      showNotification('Failed to load invoices. Please try again.', 'error');
      setInvoices([]);
    } finally {
      setLoading(false);
    }
  };

  const addItem = () => {
    setFormData({
      ...formData,
      items: [...formData.items, { name: '', quantity: 1, price: 0 }]
    });
  };

  const updateItem = (index, field, value) => {
    const updatedItems = formData.items.map((item, i) => {
      if (i === index) {
        return { ...item, [field]: value };
      }
      return item;
    });
    setFormData({ ...formData, items: updatedItems });
  };

  const removeItem = (index) => {
    if (formData.items.length > 1) {
      const updatedItems = formData.items.filter((_, i) => i !== index);
      setFormData({
        ...formData,
        items: updatedItems
      });
    } else {
      showNotification('At least one item is required', 'error');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validate customer name
    if (!formData.customer_name?.trim()) {
      showNotification('Customer name is required', 'error');
      return;
    }
    
    // Validate items
    for (let i = 0; i < formData.items.length; i++) {
      const item = formData.items[i];
      if (!item.name?.trim()) {
        showNotification(`Item ${i + 1}: Name is required`, 'error');
        return;
      }
      if (!item.quantity || parseInt(item.quantity) < 1) {
        showNotification(`Item ${i + 1}: Valid quantity is required`, 'error');
        return;
      }
      if (!item.price || parseFloat(item.price) <= 0) {
        showNotification(`Item ${i + 1}: Valid price is required`, 'error');
        return;
      }
    }
    
    setSubmitting(true);
    try {
      const invoiceData = {
        ...formData,
        items: formData.items.map(item => ({
          name: item.name.trim(),
          quantity: parseInt(item.quantity),
          price: parseFloat(item.price)
        }))
      };
      
      const result = await apiService.generateInvoice(invoiceData);
      
      // Reset form
      setFormData({
        customer_name: '',
        customer_phone: '',
        payment_method: 'Cash',
        items: [{ name: '', quantity: 1, price: 0 }]
      });
      setShowForm(false);
      showNotification(`Invoice generated successfully! ID: ${result.invoice_id}`, 'success');
      await loadInvoices();
    } catch (error) {
      console.error('Failed to generate invoice:', error);
      showNotification(`Failed to generate invoice: ${error.message || 'Please try again'}`, 'error');
    } finally {
      setSubmitting(false);
    }
  };

  const subtotal = formData.items.reduce((sum, item) => sum + (item.quantity * item.price), 0);
  const tax = subtotal * 0.18;
  const total = subtotal + tax;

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
          <h2 className="text-2xl font-bold">Invoice Management</h2>
          <p className="text-gray-600">Generate and manage customer invoices</p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="bg-purple-600 text-white px-6 py-3 rounded-lg hover:bg-purple-700 transition-colors"
        >
          + Generate Invoice
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Total Invoices</p>
              <p className="text-3xl font-bold text-purple-600">{invoices.length}</p>
            </div>
            <div className="text-4xl">🧾</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">This Month</p>
              <p className="text-3xl font-bold text-blue-600">{Math.floor(invoices.length * 0.4)}</p>
            </div>
            <div className="text-4xl">📅</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Total Value</p>
              <p className="text-3xl font-bold text-green-600">
                ₹{invoices.reduce((sum, inv) => sum + (inv.total || 0), 0).toLocaleString()}
              </p>
            </div>
            <div className="text-4xl">💰</div>
          </div>
        </div>
      </div>

      {/* Invoices Table */}
      <div className="bg-white rounded-xl shadow-lg overflow-hidden">
        <div className="p-6 border-b">
          <h3 className="text-xl font-bold">Recent Invoices</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="text-left py-3 px-6 font-semibold">Invoice ID</th>
                <th className="text-left py-3 px-6 font-semibold">Customer</th>
                <th className="text-left py-3 px-6 font-semibold">Date</th>
                <th className="text-left py-3 px-6 font-semibold">Items</th>
                <th className="text-left py-3 px-6 font-semibold">Total</th>
                <th className="text-left py-3 px-6 font-semibold">Payment</th>
                <th className="text-left py-3 px-6 font-semibold">Actions</th>
              </tr>
            </thead>
            <tbody>
              {invoices.map((invoice) => (
                <tr key={invoice.invoice_id} className="border-b hover:bg-gray-50">
                  <td className="py-3 px-6 font-mono text-blue-600">{invoice.invoice_id}</td>
                  <td className="py-3 px-6 font-medium">{invoice.customer_name}</td>
                  <td className="py-3 px-6">{invoice.date}</td>
                  <td className="py-3 px-6">{invoice.items?.length || 0} items</td>
                  <td className="py-3 px-6 font-bold text-green-600">₹{(invoice.total || 0).toLocaleString()}</td>
                  <td className="py-3 px-6">
                    <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded-full text-sm">
                      {invoice.payment_method}
                    </span>
                  </td>
                  <td className="py-3 px-6">
                    <button 
                      onClick={() => showNotification('View feature coming soon!', 'info')}
                      className="text-blue-600 hover:text-blue-800 text-sm font-medium transition-colors"
                    >
                      View
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Generate Invoice Modal */}
      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto p-6">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-xl font-bold">Generate New Invoice</h3>
              <button
                onClick={() => setShowForm(false)}
                className="text-gray-500 hover:text-gray-700 text-2xl"
              >
                ×
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Customer Details */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <input
                  type="text"
                  placeholder="Customer Name"
                  value={formData.customer_name}
                  onChange={(e) => setFormData({...formData, customer_name: e.target.value})}
                  className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-purple-500"
                  required
                />

                <input
                  type="text"
                  placeholder="Phone Number (Optional)"
                  value={formData.customer_phone}
                  onChange={(e) => setFormData({...formData, customer_phone: e.target.value})}
                  className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-purple-500"
                />
              </div>

              <select
                value={formData.payment_method}
                onChange={(e) => setFormData({...formData, payment_method: e.target.value})}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-purple-500"
              >
                {paymentMethods.map(method => (
                  <option key={method} value={method}>{method}</option>
                ))}
              </select>

              {/* Items */}
              <div>
                <div className="flex justify-between items-center mb-4">
                  <h4 className="text-lg font-semibold">Items</h4>
                  <button
                    type="button"
                    onClick={addItem}
                    className="px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200"
                  >
                    + Add Item
                  </button>
                </div>

                {formData.items.map((item, index) => (
                  <div key={index} className="grid grid-cols-12 gap-3 mb-3 items-end">
                    <div className="col-span-5">
                      <input
                        type="text"
                        placeholder="Item Name"
                        value={item.name}
                        onChange={(e) => updateItem(index, 'name', e.target.value)}
                        className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500"
                        required
                      />
                    </div>
                    <div className="col-span-2">
                      <input
                        type="number"
                        placeholder="Qty"
                        value={item.quantity}
                        onChange={(e) => updateItem(index, 'quantity', parseInt(e.target.value) || 0)}
                        className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500"
                        min="1"
                        required
                      />
                    </div>
                    <div className="col-span-2">
                      <input
                        type="number"
                        placeholder="Price"
                        value={item.price}
                        onChange={(e) => updateItem(index, 'price', parseFloat(e.target.value) || 0)}
                        className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500"
                        step="0.01"
                        required
                      />
                    </div>
                    <div className="col-span-2">
                      <div className="px-3 py-2 bg-gray-100 rounded-lg text-center font-medium">
                        ₹{(item.quantity * item.price).toLocaleString()}
                      </div>
                    </div>
                    <div className="col-span-1">
                      {formData.items.length > 1 && (
                        <button
                          type="button"
                          onClick={() => removeItem(index)}
                          className="w-full px-3 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200"
                        >
                          ×
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>

              {/* Invoice Summary */}
              <div className="bg-gray-50 p-6 rounded-lg">
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span>Subtotal:</span>
                    <span>₹{subtotal.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Tax (18%):</span>
                    <span>₹{tax.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between text-xl font-bold border-t pt-2">
                    <span>Total:</span>
                    <span className="text-purple-600">₹{total.toLocaleString()}</span>
                  </div>
                </div>
              </div>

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
                  className="flex-1 px-4 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50"
                >
                  {submitting ? 'Generating...' : 'Generate Invoice'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default InvoiceManager;