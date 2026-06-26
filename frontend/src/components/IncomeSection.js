import React, { useState, useEffect } from 'react';
import BillModal from './BillModal';
import apiService from '../services/api';

const IncomeSection = ({ theme = 'light' }) => {
  const [selectedBill, setSelectedBill] = useState(null);
  const [bills, setBills] = useState([]);
  const [sales, setSales] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [newSale, setNewSale] = useState({
    product_name: '',
    category: 'Clothing',
    quantity: 1,
    unit_price: '',
    customer_name: '',
    date: new Date().toISOString().split('T')[0]
  });
  const [mockBills] = useState([
    {
      id: 'B001',
      customerName: 'John Doe',
      date: '2024-01-15',
      items: [
        { name: 'Cotton Shirt', price: 1200, quantity: 2, tax: 0 },
        { name: 'Silk Scarf', price: 800, quantity: 1, tax: 0 }
      ],
      total: 3200,
      taxApplied: false
    },
    {
      id: 'B002',
      customerName: 'Jane Smith',
      date: '2024-01-16',
      items: [
        { name: 'Wool Jacket', price: 2500, quantity: 1, tax: 0 },
        { name: 'Cotton Pants', price: 900, quantity: 2, tax: 0 }
      ],
      total: 4300,
      taxApplied: false
    },
    {
      id: 'B003',
      customerName: 'Mike Johnson',
      date: '2024-01-17',
      items: [
        { name: 'Linen Dress', price: 1800, quantity: 1, tax: 0 },
        { name: 'Cotton T-shirt', price: 600, quantity: 3, tax: 0 }
      ],
      total: 3600,
      taxApplied: false
    }
  ]);

  useEffect(() => {
    loadSales();
  }, []);

  const loadSales = async () => {
    try {
      const data = await apiService.getSales();
      if (data.length > 0) {
        setSales(data);
        setBills(mockBills);
      } else {
        setBills(mockBills);
      }
    } catch (error) {
      console.error('Failed to load sales:', error);
      setBills(mockBills);
    } finally {
      setLoading(false);
    }
  };

  const handleAddSale = async (e) => {
    e.preventDefault();
    try {
      await apiService.addSale({
        ...newSale,
        quantity: parseInt(newSale.quantity),
        unit_price: parseFloat(newSale.unit_price)
      });
      setNewSale({
        product_name: '',
        category: 'Clothing',
        quantity: 1,
        unit_price: '',
        customer_name: '',
        date: new Date().toISOString().split('T')[0]
      });
      setShowAddForm(false);
      loadSales();
    } catch (error) {
      console.error('Failed to add sale:', error);
    }
  };

  const calculateTax = (billId) => {
    setBills(prevBills => 
      prevBills.map(bill => {
        if (bill.id === billId) {
          const updatedItems = bill.items.map(item => {
            const taxRate = item.price > 1000 ? 0.12 : 0.05;
            const tax = item.price * item.quantity * taxRate;
            return { ...item, tax };
          });
          
          const subtotal = updatedItems.reduce((sum, item) => sum + (item.price * item.quantity), 0);
          const totalTax = updatedItems.reduce((sum, item) => sum + item.tax, 0);
          const total = subtotal + totalTax;
          
          return {
            ...bill,
            items: updatedItems,
            total,
            taxApplied: true
          };
        }
        return bill;
      })
    );
  };

  const totalIncome = bills.reduce((sum, bill) => sum + bill.total, 0) + 
                      sales.reduce((sum, sale) => sum + (sale.total_amount || 0), 0);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Loading income data...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl shadow-lg p-6 border border-gray-100`}>
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-gray-800">Income Overview</h2>
          <div className="flex items-center space-x-4">
            <button
              onClick={() => setShowAddForm(true)}
              className="btn-primary"
            >
              + Add Sale
            </button>
            <div className="text-right">
              <p className="text-sm text-gray-600">Total Income</p>
              <p className="text-3xl font-bold text-green-600">₹{totalIncome.toLocaleString()}</p>
            </div>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full table-auto">
            <thead>
              <tr className="bg-gray-50 border-b">
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Bill ID</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Customer</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Date</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Total</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Tax Status</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Actions</th>
              </tr>
            </thead>
            <tbody>
              {bills.map((bill) => (
                <tr key={bill.id} className="border-b hover:bg-gray-50 transition-colors">
                  <td className="py-3 px-4">
                    <button
                      onClick={() => setSelectedBill(bill)}
                      className="text-blue-600 hover:text-blue-800 font-semibold"
                    >
                      {bill.id}
                    </button>
                  </td>
                  <td className="py-3 px-4 text-gray-800">{bill.customerName}</td>
                  <td className="py-3 px-4 text-gray-600">{bill.date}</td>
                  <td className="py-3 px-4 font-semibold text-green-600">₹{bill.total.toLocaleString()}</td>
                  <td className="py-3 px-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      bill.taxApplied ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
                    }`}>
                      {bill.taxApplied ? 'Tax Applied' : 'No Tax'}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    <div className="flex space-x-2">
                      <button
                        onClick={() => setSelectedBill(bill)}
                        className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                      >
                        View
                      </button>
                      {!bill.taxApplied && (
                        <button
                          onClick={() => calculateTax(bill.id)}
                          className="bg-purple-600 text-white px-3 py-1 rounded text-sm hover:bg-purple-700 transition-colors"
                        >
                          Set Tax
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {sales.length > 0 && (
        <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl shadow-lg p-6 border border-gray-100 mt-6`}>
          <h3 className="text-xl font-bold mb-4">Recent Sales</h3>
          <div className="overflow-x-auto">
            <table className="w-full table-auto">
              <thead>
                <tr className="bg-gray-50 border-b">
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Product</th>
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Customer</th>
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Quantity</th>
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Unit Price</th>
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Total</th>
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Date</th>
                </tr>
              </thead>
              <tbody>
                {sales.map((sale) => (
                  <tr key={sale.sale_id} className="border-b hover:bg-gray-50 transition-colors">
                    <td className="py-3 px-4 text-gray-800">{sale.product_name}</td>
                    <td className="py-3 px-4 text-gray-800">{sale.customer_name || 'N/A'}</td>
                    <td className="py-3 px-4 text-gray-600">{sale.quantity}</td>
                    <td className="py-3 px-4 text-gray-600">₹{sale.unit_price}</td>
                    <td className="py-3 px-4 font-semibold text-green-600">₹{sale.total_amount.toLocaleString()}</td>
                    <td className="py-3 px-4 text-gray-600">{sale.date}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {showAddForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-xl font-bold">Add New Sale</h3>
              <button
                onClick={() => setShowAddForm(false)}
                className="text-gray-500 hover:text-gray-700 text-2xl font-bold"
              >
                ×
              </button>
            </div>
            
            <form onSubmit={handleAddSale} className="space-y-4">
              <input
                type="text"
                placeholder="Product Name"
                value={newSale.product_name}
                onChange={(e) => setNewSale({...newSale, product_name: e.target.value})}
                className="w-full px-3 py-2 border rounded-lg"
                required
              />
              
              <select
                value={newSale.category}
                onChange={(e) => setNewSale({...newSale, category: e.target.value})}
                className="w-full px-3 py-2 border rounded-lg"
              >
                <option value="Clothing">Clothing</option>
                <option value="Fabric">Fabric</option>
                <option value="Accessories">Accessories</option>
              </select>
              
              <input
                type="number"
                placeholder="Quantity"
                value={newSale.quantity}
                onChange={(e) => setNewSale({...newSale, quantity: e.target.value})}
                className="w-full px-3 py-2 border rounded-lg"
                min="1"
                required
              />
              
              <input
                type="number"
                placeholder="Unit Price"
                value={newSale.unit_price}
                onChange={(e) => setNewSale({...newSale, unit_price: e.target.value})}
                className="w-full px-3 py-2 border rounded-lg"
                step="0.01"
                required
              />
              
              <input
                type="text"
                placeholder="Customer Name (Optional)"
                value={newSale.customer_name}
                onChange={(e) => setNewSale({...newSale, customer_name: e.target.value})}
                className="w-full px-3 py-2 border rounded-lg"
              />
              
              <input
                type="date"
                value={newSale.date}
                onChange={(e) => setNewSale({...newSale, date: e.target.value})}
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
                  Add Sale
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {selectedBill && (
        <BillModal
          bill={selectedBill}
          onClose={() => setSelectedBill(null)}
        />
      )}
    </div>
  );
};

export default IncomeSection;