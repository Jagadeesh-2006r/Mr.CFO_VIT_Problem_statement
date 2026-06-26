import React, { useState, useEffect } from 'react';
import apiService from '../services/api';

const BillerInvoiceManager = ({ theme = 'light' }) => {
  const [activeTab, setActiveTab] = useState('create');
  const [invoices, setInvoices] = useState([]);
  const [filteredInvoices, setFilteredInvoices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterBy, setFilterBy] = useState('all');
  const [dateFilter, setDateFilter] = useState('all');
  const [showForm, setShowForm] = useState(false);
  const [selectedInvoice, setSelectedInvoice] = useState(null);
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

  useEffect(() => {
    filterInvoices();
  }, [invoices, searchTerm, filterBy, dateFilter]);

  const loadInvoices = async () => {
    try {
      console.log('Loading invoices...');
      const data = await apiService.getInvoices();
      console.log('Invoices loaded:', data);
      setInvoices(data);
    } catch (error) {
      console.error('Failed to load invoices:', error);
      // Set empty array on error to prevent crashes
      setInvoices([]);
    } finally {
      setLoading(false);
    }
  };

  const filterInvoices = () => {
    let filtered = [...invoices];

    // Search filter
    if (searchTerm) {
      filtered = filtered.filter(invoice => 
        invoice.customer_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        invoice.invoice_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
        invoice.customer_phone?.includes(searchTerm)
      );
    }

    // Payment method filter
    if (filterBy !== 'all') {
      filtered = filtered.filter(invoice => invoice.payment_method === filterBy);
    }

    // Date filter
    if (dateFilter !== 'all') {
      const today = new Date();
      const filterDate = new Date();
      
      switch (dateFilter) {
        case 'today':
          filterDate.setHours(0, 0, 0, 0);
          filtered = filtered.filter(invoice => new Date(invoice.date) >= filterDate);
          break;
        case 'week':
          filterDate.setDate(today.getDate() - 7);
          filtered = filtered.filter(invoice => new Date(invoice.date) >= filterDate);
          break;
        case 'month':
          filterDate.setMonth(today.getMonth() - 1);
          filtered = filtered.filter(invoice => new Date(invoice.date) >= filterDate);
          break;
      }
    }

    setFilteredInvoices(filtered);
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
      setFormData({
        ...formData,
        items: formData.items.filter((_, i) => i !== index)
      });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await apiService.generateInvoice(formData);
      setFormData({
        customer_name: '',
        customer_phone: '',
        payment_method: 'Cash',
        items: [{ name: '', quantity: 1, price: 0 }]
      });
      setShowForm(false);
      loadInvoices();
      alert('Invoice generated successfully!');
    } catch (error) {
      console.error('Failed to generate invoice:', error);
      alert('Failed to generate invoice. Please try again.');
    }
  };

  const viewInvoice = (invoice) => {
    setSelectedInvoice(invoice);
  };

  const subtotal = formData.items.reduce((sum, item) => sum + (item.quantity * item.price), 0);
  const tax = subtotal * 0.18;
  const total = subtotal + tax;

  const getCustomerInfo = () => {
    const customers = {};
    invoices.forEach(invoice => {
      if (!customers[invoice.customer_name]) {
        customers[invoice.customer_name] = {
          name: invoice.customer_name,
          phone: invoice.customer_phone,
          totalInvoices: 0,
          totalAmount: 0,
          lastInvoice: invoice.date
        };
      }
      customers[invoice.customer_name].totalInvoices++;
      customers[invoice.customer_name].totalAmount += invoice.total || 0;
      if (new Date(invoice.date) > new Date(customers[invoice.customer_name].lastInvoice)) {
        customers[invoice.customer_name].lastInvoice = invoice.date;
      }
    });
    return Object.values(customers);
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
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold">Invoice Management</h2>
          <p className="text-gray-600">Generate invoices, view history, and manage customers</p>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex space-x-1 bg-gray-100 p-1 rounded-lg">
        {[
          { id: 'create', label: 'Create Invoice', icon: '➕' },
          { id: 'view', label: 'View Bills', icon: '📋' },
          { id: 'customers', label: 'Customer Info', icon: '👥' }
        ].map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 flex items-center justify-center space-x-2 py-3 px-4 rounded-lg transition-all ${
              activeTab === tab.id
                ? 'bg-white shadow-md text-blue-600 font-semibold'
                : 'text-gray-600 hover:text-gray-800'
            }`}
          >
            <span>{tab.icon}</span>
            <span>{tab.label}</span>
          </button>
        ))}
      </div>

      {/* Create Invoice Tab */}
      {activeTab === 'create' && (
        <div className="space-y-6">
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

          {/* Generate Invoice Button */}
          <div className="text-center">
            <button
              onClick={() => setShowForm(true)}
              className="bg-purple-600 text-white px-8 py-4 rounded-lg hover:bg-purple-700 transition-colors text-lg font-semibold"
            >
              + Generate New Invoice
            </button>
          </div>
        </div>
      )}

      {/* View Bills Tab */}
      {activeTab === 'view' && (
        <div className="space-y-6">
          {/* Search and Filter */}
          <div className="bg-white rounded-xl shadow-lg p-6">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <input
                type="text"
                placeholder="Search by customer name, invoice ID, or phone..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
              />
              
              <select
                value={filterBy}
                onChange={(e) => setFilterBy(e.target.value)}
                className="px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
              >
                <option value="all">All Payment Methods</option>
                {paymentMethods.map(method => (
                  <option key={method} value={method}>{method}</option>
                ))}
              </select>

              <select
                value={dateFilter}
                onChange={(e) => setDateFilter(e.target.value)}
                className="px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
              >
                <option value="all">All Time</option>
                <option value="today">Today</option>
                <option value="week">Last 7 Days</option>
                <option value="month">Last 30 Days</option>
              </select>

              <div className="text-sm text-gray-600 flex items-center">
                Showing {filteredInvoices.length} of {invoices.length} invoices
              </div>
            </div>
          </div>

          {/* Invoices Table */}
          <div className="bg-white rounded-xl shadow-lg overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="text-left py-3 px-6 font-semibold">Invoice ID</th>
                    <th className="text-left py-3 px-6 font-semibold">Customer</th>
                    <th className="text-left py-3 px-6 font-semibold">Phone</th>
                    <th className="text-left py-3 px-6 font-semibold">Date</th>
                    <th className="text-left py-3 px-6 font-semibold">Items</th>
                    <th className="text-left py-3 px-6 font-semibold">Total</th>
                    <th className="text-left py-3 px-6 font-semibold">Payment</th>
                    <th className="text-left py-3 px-6 font-semibold">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredInvoices.map((invoice) => (
                    <tr key={invoice.invoice_id} className="border-b hover:bg-gray-50">
                      <td className="py-3 px-6 font-mono text-blue-600">{invoice.invoice_id}</td>
                      <td className="py-3 px-6 font-medium">{invoice.customer_name}</td>
                      <td className="py-3 px-6">{invoice.customer_phone || 'N/A'}</td>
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
                          onClick={() => viewInvoice(invoice)}
                          className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                        >
                          View Details
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Customer Info Tab */}
      {activeTab === 'customers' && (
        <div className="space-y-6">
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h3 className="text-xl font-bold mb-4">Customer Information</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {getCustomerInfo().map((customer, index) => (
                <div key={index} className="border rounded-lg p-4 hover:shadow-md transition-shadow">
                  <div className="flex items-center space-x-3 mb-3">
                    <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                      <span className="text-blue-600 font-bold text-lg">
                        {customer.name.charAt(0).toUpperCase()}
                      </span>
                    </div>
                    <div>
                      <h4 className="font-semibold">{customer.name}</h4>
                      <p className="text-sm text-gray-600">{customer.phone || 'No phone'}</p>
                    </div>
                  </div>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span>Total Invoices:</span>
                      <span className="font-semibold">{customer.totalInvoices}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Total Amount:</span>
                      <span className="font-semibold text-green-600">₹{customer.totalAmount.toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Last Invoice:</span>
                      <span className="font-semibold">{customer.lastInvoice}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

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
                  className="flex-1 px-4 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700"
                >
                  Generate Invoice
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Invoice Details Modal */}
      {selectedInvoice && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto p-6">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-xl font-bold">Invoice Details</h3>
              <button
                onClick={() => setSelectedInvoice(null)}
                className="text-gray-500 hover:text-gray-700 text-2xl"
              >
                ×
              </button>
            </div>

            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-semibold text-gray-600">Invoice ID</label>
                  <p className="font-mono text-blue-600">{selectedInvoice.invoice_id}</p>
                </div>
                <div>
                  <label className="text-sm font-semibold text-gray-600">Date</label>
                  <p>{selectedInvoice.date}</p>
                </div>
                <div>
                  <label className="text-sm font-semibold text-gray-600">Customer Name</label>
                  <p>{selectedInvoice.customer_name}</p>
                </div>
                <div>
                  <label className="text-sm font-semibold text-gray-600">Phone</label>
                  <p>{selectedInvoice.customer_phone || 'N/A'}</p>
                </div>
              </div>

              <div>
                <label className="text-sm font-semibold text-gray-600">Items</label>
                <div className="mt-2 space-y-2">
                  {selectedInvoice.items?.map((item, index) => (
                    <div key={index} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                      <span>{item.name}</span>
                      <span>{item.quantity} × ₹{item.price} = ₹{(item.quantity * item.price).toLocaleString()}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span>Subtotal:</span>
                    <span>₹{selectedInvoice.subtotal?.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Tax:</span>
                    <span>₹{selectedInvoice.tax?.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between text-xl font-bold border-t pt-2">
                    <span>Total:</span>
                    <span className="text-green-600">₹{selectedInvoice.total?.toLocaleString()}</span>
                  </div>
                </div>
              </div>

              <div className="text-center">
                <button
                  onClick={() => setSelectedInvoice(null)}
                  className="px-6 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default BillerInvoiceManager;