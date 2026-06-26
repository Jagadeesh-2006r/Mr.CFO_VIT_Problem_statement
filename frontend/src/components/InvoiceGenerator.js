import React, { useState, useEffect } from 'react';
import apiService from '../services/api';

const InvoiceGenerator = ({ theme = 'light' }) => {
  const [invoices, setInvoices] = useState([]);
  const [loading, setLoading] = useState(true);
  
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newInvoice, setNewInvoice] = useState({
    customer_name: '',
    customer_phone: '',
    payment_method: 'Cash',
    items: [{ name: '', quantity: 1, price: 0 }]
  });

  useEffect(() => {
    loadInvoices();
  }, []);

  const loadInvoices = async () => {
    try {
      const data = await apiService.getInvoices();
      setInvoices(data);
    } catch (error) {
      console.error('Failed to load invoices:', error);
      setInvoices([{
        invoice_id: 'INV-001',
        customer_name: 'ABC Textiles',
        date: '2024-01-20',
        items: [{ name: 'Cotton Fabric', quantity: 50, price: 120 }],
        total: 6000,
        status: 'Paid'
      }]);
    } finally {
      setLoading(false);
    }
  };

  const addItem = () => {
    setNewInvoice({
      ...newInvoice,
      items: [...newInvoice.items, { name: '', quantity: 1, price: 0 }]
    });
  };

  const updateItem = (index, field, value) => {
    const updatedItems = newInvoice.items.map((item, i) => {
      if (i === index) {
        return { ...item, [field]: value };
      }
      return item;
    });
    setNewInvoice({ ...newInvoice, items: updatedItems });
  };

  const removeItem = (index) => {
    setNewInvoice({
      ...newInvoice,
      items: newInvoice.items.filter((_, i) => i !== index)
    });
  };

  const createInvoice = async (e) => {
    e.preventDefault();
    try {
      await apiService.generateInvoice(newInvoice);
      setNewInvoice({
        customer_name: '',
        customer_phone: '',
        payment_method: 'Cash',
        items: [{ name: '', quantity: 1, price: 0 }]
      });
      setShowCreateForm(false);
      loadInvoices();
    } catch (error) {
      console.error('Failed to create invoice:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Loading invoices...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl shadow-lg p-6 border border-gray-100`}>
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold">Invoice Management</h2>
          <button
            onClick={() => setShowCreateForm(true)}
            className="btn-primary"
          >
            + Generate Invoice
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full table-auto">
            <thead>
              <tr className={`${theme === 'dark' ? 'bg-gray-700' : 'bg-gray-50'} border-b`}>
                <th className="text-left py-3 px-4 font-semibold">Invoice ID</th>
                <th className="text-left py-3 px-4 font-semibold">Customer</th>
                <th className="text-left py-3 px-4 font-semibold">Date</th>
                <th className="text-left py-3 px-4 font-semibold">Total</th>
                <th className="text-left py-3 px-4 font-semibold">Status</th>
              </tr>
            </thead>
            <tbody>
              {invoices.map((invoice) => (
                <tr key={invoice.invoice_id || invoice.id} className={`border-b ${theme === 'dark' ? 'hover:bg-gray-700' : 'hover:bg-gray-50'} transition-colors`}>
                  <td className="py-3 px-4 font-semibold text-blue-600">{invoice.invoice_id || invoice.id}</td>
                  <td className="py-3 px-4">{invoice.customer_name || invoice.customerName}</td>
                  <td className="py-3 px-4">{invoice.date}</td>
                  <td className="py-3 px-4 font-semibold text-green-600">₹{(invoice.total || 0).toLocaleString()}</td>
                  <td className="py-3 px-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      (invoice.status || 'Pending') === 'Paid' 
                        ? 'bg-green-100 text-green-800' 
                        : 'bg-yellow-100 text-yellow-800'
                    }`}>
                      {invoice.status || 'Pending'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {showCreateForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto p-6`}>
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-xl font-bold">Generate New Invoice</h3>
              <button
                onClick={() => setShowCreateForm(false)}
                className={`${theme === 'dark' ? 'text-gray-400 hover:text-gray-200' : 'text-gray-500 hover:text-gray-700'} text-2xl font-bold`}
              >
                ×
              </button>
            </div>

            <form onSubmit={createInvoice} className="space-y-6">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Customer Name</label>
                  <input
                    type="text"
                    value={newInvoice.customer_name}
                    onChange={(e) => setNewInvoice({...newInvoice, customer_name: e.target.value})}
                    className={`w-full px-3 py-2 border rounded-lg ${theme === 'dark' ? 'bg-gray-700 border-gray-600 text-white' : 'border-gray-300'}`}
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Phone (Optional)</label>
                  <input
                    type="text"
                    value={newInvoice.customer_phone}
                    onChange={(e) => setNewInvoice({...newInvoice, customer_phone: e.target.value})}
                    className={`w-full px-3 py-2 border rounded-lg ${theme === 'dark' ? 'bg-gray-700 border-gray-600 text-white' : 'border-gray-300'}`}
                  />
                </div>
              </div>

              <div>
                <div className="flex justify-between items-center mb-4">
                  <h4 className="text-lg font-semibold">Items</h4>
                  <button type="button" onClick={addItem} className="btn-secondary">
                    + Add Item
                  </button>
                </div>
                
                {newInvoice.items.map((item, index) => (
                  <div key={index} className="grid grid-cols-12 gap-3 mb-3 items-end">
                    <div className="col-span-4">
                      <label className="block text-sm font-medium mb-1">Item Name</label>
                      <input
                        type="text"
                        value={item.name}
                        onChange={(e) => updateItem(index, 'name', e.target.value)}
                        className={`w-full px-3 py-2 border rounded-lg ${theme === 'dark' ? 'bg-gray-700 border-gray-600 text-white' : 'border-gray-300'}`}
                        required
                      />
                    </div>
                    <div className="col-span-2">
                      <label className="block text-sm font-medium mb-1">Quantity</label>
                      <input
                        type="number"
                        value={item.quantity}
                        onChange={(e) => updateItem(index, 'quantity', parseInt(e.target.value) || 0)}
                        className={`w-full px-3 py-2 border rounded-lg ${theme === 'dark' ? 'bg-gray-700 border-gray-600 text-white' : 'border-gray-300'}`}
                        min="1"
                        required
                      />
                    </div>
                    <div className="col-span-2">
                      <label className="block text-sm font-medium mb-1">Price</label>
                      <input
                        type="number"
                        value={item.price}
                        onChange={(e) => updateItem(index, 'price', parseFloat(e.target.value) || 0)}
                        className={`w-full px-3 py-2 border rounded-lg ${theme === 'dark' ? 'bg-gray-700 border-gray-600 text-white' : 'border-gray-300'}`}
                        min="0"
                        step="0.01"
                        required
                      />
                    </div>
                    <div className="col-span-3">
                      <label className="block text-sm font-medium mb-1">Amount</label>
                      <input
                        type="text"
                        value={`₹${(item.quantity * item.price).toLocaleString()}`}
                        readOnly
                        className={`w-full px-3 py-2 border rounded-lg bg-gray-100 ${theme === 'dark' ? 'bg-gray-600 border-gray-600 text-white' : 'border-gray-300'}`}
                      />
                    </div>
                    <div className="col-span-1">
                      {newInvoice.items.length > 1 && (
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

              <div className="border-t pt-4">
                <div className="flex justify-between items-center text-xl font-bold">
                  <span>Total Amount:</span>
                  <span className="text-green-600">
                    ₹{newInvoice.items.reduce((sum, item) => sum + (item.quantity * item.price), 0).toLocaleString()}
                  </span>
                </div>
              </div>

              <div className="flex space-x-3 pt-4">
                <button
                  type="button"
                  onClick={() => setShowCreateForm(false)}
                  className="btn-secondary flex-1"
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary flex-1">
                  Generate Invoice
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default InvoiceGenerator;