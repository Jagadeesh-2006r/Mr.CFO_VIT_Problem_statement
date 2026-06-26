import React, { useState, useEffect } from 'react';
import apiService from '../services/api';
import { useNotification } from './Notification';

const SalesManager = ({ theme = 'light' }) => {
  const [sales, setSales] = useState([]);
  const [filteredSales, setFilteredSales] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterCategory, setFilterCategory] = useState('all');
  const [dateRange, setDateRange] = useState('all');
  const [sortBy, setSortBy] = useState('date');
  const [sortOrder, setSortOrder] = useState('desc');
  const [selectedSales, setSelectedSales] = useState([]);
  const [showBulkActions, setShowBulkActions] = useState(false);
  const { showNotification, NotificationComponent } = useNotification();
  const [formData, setFormData] = useState({
    product_name: '',
    category: 'Clothing',
    quantity: 1,
    unit_price: '',
    customer_name: '',
    date: new Date().toISOString().split('T')[0]
  });

  const categories = ['Clothing', 'Fabric', 'Accessories', 'Footwear', 'Home Textiles', 'Other'];

  useEffect(() => {
    loadSales();
  }, []);

  useEffect(() => {
    filterAndSortSales();
  }, [sales, searchTerm, filterCategory, dateRange, sortBy, sortOrder]);

  const filterAndSortSales = () => {
    let filtered = [...sales];

    // Search filter
    if (searchTerm) {
      filtered = filtered.filter(sale => 
        sale.product_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        sale.customer_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        sale.category.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    // Category filter
    if (filterCategory !== 'all') {
      filtered = filtered.filter(sale => sale.category === filterCategory);
    }

    // Date range filter
    if (dateRange !== 'all') {
      const today = new Date();
      const filterDate = new Date();
      
      switch (dateRange) {
        case 'today':
          filterDate.setHours(0, 0, 0, 0);
          filtered = filtered.filter(sale => new Date(sale.date) >= filterDate);
          break;
        case 'week':
          filterDate.setDate(today.getDate() - 7);
          filtered = filtered.filter(sale => new Date(sale.date) >= filterDate);
          break;
        case 'month':
          filterDate.setMonth(today.getMonth() - 1);
          filtered = filtered.filter(sale => new Date(sale.date) >= filterDate);
          break;
      }
    }

    // Sort
    filtered.sort((a, b) => {
      let aVal, bVal;
      switch (sortBy) {
        case 'date':
          aVal = new Date(a.date);
          bVal = new Date(b.date);
          break;
        case 'amount':
          aVal = a.total_amount;
          bVal = b.total_amount;
          break;
        case 'product':
          aVal = a.product_name.toLowerCase();
          bVal = b.product_name.toLowerCase();
          break;
        case 'customer':
          aVal = (a.customer_name || '').toLowerCase();
          bVal = (b.customer_name || '').toLowerCase();
          break;
        default:
          return 0;
      }
      
      if (sortOrder === 'asc') {
        return aVal > bVal ? 1 : -1;
      } else {
        return aVal < bVal ? 1 : -1;
      }
    });

    setFilteredSales(filtered);
  };

  const handleSelectAll = (checked) => {
    if (checked) {
      setSelectedSales(filteredSales.map(sale => sale.sale_id));
    } else {
      setSelectedSales([]);
    }
  };

  const handleSelectSale = (saleId, checked) => {
    if (checked) {
      setSelectedSales([...selectedSales, saleId]);
    } else {
      setSelectedSales(selectedSales.filter(id => id !== saleId));
    }
  };

  const exportToCSV = () => {
    try {
      const dataToExport = selectedSales.length > 0 
        ? filteredSales.filter(sale => selectedSales.includes(sale.sale_id))
        : filteredSales;
      
      if (dataToExport.length === 0) {
        showNotification('No data to export', 'error');
        return;
      }
      
      const csvContent = [
        ['Date', 'Product', 'Category', 'Customer', 'Quantity', 'Unit Price', 'Total Amount'],
        ...dataToExport.map(sale => [
          sale.date || '',
          sale.product_name || '',
          sale.category || '',
          sale.customer_name || 'Walk-in',
          sale.quantity || 0,
          sale.unit_price || 0,
          sale.total_amount || 0
        ])
      ].map(row => row.join(',')).join('\n');
      
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `sales-export-${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
      
      showNotification(`Exported ${dataToExport.length} sales records successfully`, 'success');
    } catch (error) {
      console.error('Export failed:', error);
      showNotification('Failed to export data. Please try again.', 'error');
    }
  };

  const getQuickStats = () => {
    const today = new Date().toISOString().split('T')[0];
    const todaySales = filteredSales.filter(sale => sale.date === today);
    const thisWeek = filteredSales.filter(sale => {
      const saleDate = new Date(sale.date);
      const weekAgo = new Date();
      weekAgo.setDate(weekAgo.getDate() - 7);
      return saleDate >= weekAgo;
    });
    
    return {
      today: {
        count: todaySales.length,
        revenue: todaySales.reduce((sum, sale) => sum + sale.total_amount, 0)
      },
      week: {
        count: thisWeek.length,
        revenue: thisWeek.reduce((sum, sale) => sum + sale.total_amount, 0)
      }
    };
  };

  const quickStats = getQuickStats();

  const loadSales = async () => {
    try {
      console.log('Loading sales data...');
      const data = await apiService.getSales();
      console.log('Sales data loaded:', data);
      setSales(data || []);
    } catch (error) {
      console.error('Failed to load sales:', error);
      showNotification('Failed to load sales. Please try again.', 'error');
      setSales([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validate form data
    if (!formData.product_name?.trim()) {
      showNotification('Product name is required', 'error');
      return;
    }
    
    const unitPrice = parseFloat(formData.unit_price);
    if (!formData.unit_price || isNaN(unitPrice) || unitPrice <= 0) {
      showNotification('Valid unit price is required', 'error');
      return;
    }
    
    const quantity = parseInt(formData.quantity);
    if (!formData.quantity || isNaN(quantity) || quantity < 1) {
      showNotification('Quantity must be at least 1', 'error');
      return;
    }
    
    const saleData = {
      product_name: formData.product_name.trim(),
      category: formData.category || 'Clothing',
      quantity: quantity,
      unit_price: unitPrice,
      customer_name: formData.customer_name?.trim() || '',
      date: formData.date || new Date().toISOString().split('T')[0]
    };
    
    setSubmitting(true);
    try {
      const result = await apiService.addSale(saleData);
      
      // Reset form
      setFormData({
        product_name: '',
        category: 'Clothing',
        quantity: 1,
        unit_price: '',
        customer_name: '',
        date: new Date().toISOString().split('T')[0]
      });
      setShowForm(false);
      showNotification(`Sale added successfully! Total: ₹${(saleData.quantity * saleData.unit_price).toLocaleString()}`, 'success');
      await loadSales();
    } catch (error) {
      console.error('Failed to add sale:', error);
      showNotification(`Failed to add sale: ${error.message || 'Please try again'}`, 'error');
    } finally {
      setSubmitting(false);
    }
  };

  const totalRevenue = sales.reduce((sum, sale) => sum + (sale.total_amount || 0), 0);
  const totalQuantity = sales.reduce((sum, sale) => sum + (sale.quantity || 0), 0);
  const avgOrderValue = sales.length > 0 ? totalRevenue / sales.length : 0;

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
          <h2 className="text-2xl font-bold">Sales Management</h2>
          <p className="text-gray-600">Track sales and revenue performance</p>
        </div>
        <div className="flex space-x-3">
          <button
            onClick={() => setShowForm(true)}
            className="bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 transition-colors"
          >
            + Add Sale
          </button>
          <button
            onClick={exportToCSV}
            className="bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition-colors"
          >
            📊 Export
          </button>
          {selectedSales.length > 0 && (
            <button
              onClick={() => setShowBulkActions(!showBulkActions)}
              className="bg-purple-600 text-white px-4 py-3 rounded-lg hover:bg-purple-700 transition-colors"
            >
              Bulk ({selectedSales.length})
            </button>
          )}
        </div>
      </div>

      {/* Quick Stats */}
      <div className="bg-gradient-to-r from-green-500 to-blue-600 rounded-xl shadow-lg p-6 text-white mb-6">
        <h3 className="text-xl font-bold mb-4">📈 Quick Performance Stats</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-white bg-opacity-20 rounded-lg p-4">
            <h4 className="font-semibold mb-2">Today's Performance</h4>
            <p className="text-2xl font-bold">{quickStats.today.count} sales</p>
            <p className="text-lg">₹{quickStats.today.revenue.toLocaleString()} revenue</p>
          </div>
          <div className="bg-white bg-opacity-20 rounded-lg p-4">
            <h4 className="font-semibold mb-2">This Week</h4>
            <p className="text-2xl font-bold">{quickStats.week.count} sales</p>
            <p className="text-lg">₹{quickStats.week.revenue.toLocaleString()} revenue</p>
          </div>
        </div>
      </div>

      {/* Summary Cards */}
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
              <p className="text-gray-600">Total Sales</p>
              <p className="text-3xl font-bold text-blue-600">{sales.length}</p>
            </div>
            <div className="text-4xl">🛍️</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Items Sold</p>
              <p className="text-3xl font-bold text-purple-600">{totalQuantity}</p>
            </div>
            <div className="text-4xl">📦</div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600">Avg Order</p>
              <p className="text-3xl font-bold text-orange-600">₹{Math.round(avgOrderValue).toLocaleString()}</p>
            </div>
            <div className="text-4xl">📊</div>
          </div>
        </div>
      </div>

      {/* Top Products */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-bold mb-4">Top Selling Categories</h3>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          {categories.map(category => {
            const categoryTotal = sales
              .filter(sale => sale.category === category)
              .reduce((sum, sale) => sum + sale.total_amount, 0);
            
            return (
              <div key={category} className="text-center p-4 bg-gray-50 rounded-lg">
                <p className="text-sm text-gray-600">{category}</p>
                <p className="text-lg font-bold text-green-600">₹{categoryTotal.toLocaleString()}</p>
              </div>
            );
          })}
        </div>
      </div>

      {/* Search and Filter */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          <input
            type="text"
            placeholder="Search products, customers..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500"
          />
          
          <select
            value={filterCategory}
            onChange={(e) => setFilterCategory(e.target.value)}
            className="px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500"
          >
            <option value="all">All Categories</option>
            {categories.map(cat => (
              <option key={cat} value={cat}>{cat}</option>
            ))}
          </select>

          <select
            value={dateRange}
            onChange={(e) => setDateRange(e.target.value)}
            className="px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500"
          >
            <option value="all">All Time</option>
            <option value="today">Today</option>
            <option value="week">Last 7 Days</option>
            <option value="month">Last 30 Days</option>
          </select>

          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500"
          >
            <option value="date">Sort by Date</option>
            <option value="amount">Sort by Amount</option>
            <option value="product">Sort by Product</option>
            <option value="customer">Sort by Customer</option>
          </select>

          <button
            onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}
            className="px-4 py-2 bg-gray-100 rounded-lg hover:bg-gray-200 flex items-center justify-center"
          >
            {sortOrder === 'asc' ? '↑' : '↓'} {sortOrder.toUpperCase()}
          </button>
        </div>
        
        <div className="mt-4 text-sm text-gray-600">
          Showing {filteredSales.length} of {sales.length} sales
        </div>
      </div>

      {/* Sales Table */}
      <div className="bg-white rounded-xl shadow-lg overflow-hidden">
        <div className="p-6 border-b">
          <h3 className="text-xl font-bold">Sales Records</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="text-left py-3 px-6 font-semibold">
                  <input
                    type="checkbox"
                    checked={selectedSales.length === filteredSales.length && filteredSales.length > 0}
                    onChange={(e) => handleSelectAll(e.target.checked)}
                    className="rounded"
                  />
                </th>
                <th className="text-left py-3 px-6 font-semibold">Date</th>
                <th className="text-left py-3 px-6 font-semibold">Product</th>
                <th className="text-left py-3 px-6 font-semibold">Category</th>
                <th className="text-left py-3 px-6 font-semibold">Customer</th>
                <th className="text-left py-3 px-6 font-semibold">Qty</th>
                <th className="text-left py-3 px-6 font-semibold">Unit Price</th>
                <th className="text-left py-3 px-6 font-semibold">Total</th>
              </tr>
            </thead>
            <tbody>
              {filteredSales.length === 0 ? (
                <tr>
                  <td colSpan="8" className="py-8 px-6 text-center text-gray-500">
                    {sales.length === 0 ? 'No sales records found' : 'No sales match your filters'}
                  </td>
                </tr>
              ) : (
                filteredSales.map((sale) => (
                  <tr key={sale.sale_id} className={`border-b hover:bg-gray-50 ${selectedSales.includes(sale.sale_id) ? 'bg-blue-50' : ''}`}>
                    <td className="py-3 px-6">
                      <input
                        type="checkbox"
                        checked={selectedSales.includes(sale.sale_id)}
                        onChange={(e) => handleSelectSale(sale.sale_id, e.target.checked)}
                        className="rounded"
                      />
                    </td>
                    <td className="py-3 px-6">{new Date(sale.date).toLocaleDateString()}</td>
                    <td className="py-3 px-6 font-medium">{sale.product_name}</td>
                    <td className="py-3 px-6">
                      <span className="px-2 py-1 bg-green-100 text-green-800 rounded-full text-sm">
                        {sale.category}
                      </span>
                    </td>
                    <td className="py-3 px-6">{sale.customer_name || 'Walk-in'}</td>
                    <td className="py-3 px-6">{sale.quantity}</td>
                    <td className="py-3 px-6">₹{sale.unit_price.toLocaleString()}</td>
                    <td className="py-3 px-6 font-bold text-green-600">₹{sale.total_amount.toLocaleString()}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Sale Modal */}
      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-xl font-bold">Add New Sale</h3>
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
                placeholder="Product Name"
                value={formData.product_name}
                onChange={(e) => {
                  console.log('Product name changed:', e.target.value);
                  setFormData({...formData, product_name: e.target.value});
                }}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-green-500"
                required
              />

              <select
                value={formData.category}
                onChange={(e) => setFormData({...formData, category: e.target.value})}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-green-500"
              >
                {categories.map(cat => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>

              <div className="grid grid-cols-2 gap-4">
                <input
                  type="number"
                  placeholder="Quantity"
                  value={formData.quantity}
                  onChange={(e) => {
                    const value = e.target.value;
                    setFormData({...formData, quantity: value});
                  }}
                  className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-green-500"
                  min="1"
                  required
                />

                <input
                  type="number"
                  placeholder="Unit Price"
                  value={formData.unit_price}
                  onChange={(e) => {
                    const value = e.target.value;
                    setFormData({...formData, unit_price: value});
                  }}
                  className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-green-500"
                  step="0.01"
                  min="0.01"
                  required
                />
              </div>

              <input
                type="text"
                placeholder="Customer Name (Optional)"
                value={formData.customer_name}
                onChange={(e) => setFormData({...formData, customer_name: e.target.value})}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-green-500"
              />

              <input
                type="date"
                value={formData.date}
                onChange={(e) => setFormData({...formData, date: e.target.value})}
                className="w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-green-500"
              />

              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span>Quantity × Unit Price:</span>
                    <span>{formData.quantity} × ₹{formData.unit_price || 0}</span>
                  </div>
                  <div className="flex justify-between items-center border-t pt-2">
                    <span className="font-medium">Total Amount:</span>
                    <span className="text-xl font-bold text-green-600">
                      ₹{(formData.quantity * formData.unit_price || 0).toLocaleString()}
                    </span>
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
                  className="flex-1 px-4 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50"
                >
                  {submitting ? 'Adding...' : 'Add Sale'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default SalesManager;