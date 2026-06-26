# Additional web pages for the unified server

SALES_PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Sales Management - MR.CFO</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; }
        .header { background: #28a745; color: white; padding: 1rem; text-align: center; }
        .container { max-width: 1200px; margin: 2rem auto; padding: 0 1rem; }
        .form-section { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 2rem; }
        .form-group { margin-bottom: 1rem; }
        label { display: block; margin-bottom: 0.5rem; color: #555; font-weight: bold; }
        input, select { width: 100%; padding: 0.75rem; border: 1px solid #ddd; border-radius: 4px; }
        button { padding: 0.75rem 1.5rem; background: #28a745; color: white; border: none; border-radius: 4px; cursor: pointer; margin-right: 1rem; }
        button:hover { background: #218838; }
        .back-btn { background: #6c757d; }
        .sales-list { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .sale-item { border-bottom: 1px solid #eee; padding: 1rem 0; }
        .success { color: green; margin-top: 1rem; }
        .error { color: red; margin-top: 1rem; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Sales Management</h1>
    </div>
    
    <div class="container">
        <div class="form-section">
            <h2>Add New Sale</h2>
            <form id="salesForm">
                <div class="form-group">
                    <label for="product_name">Product Name:</label>
                    <input type="text" id="product_name" required>
                </div>
                <div class="form-group">
                    <label for="category">Category:</label>
                    <select id="category" required>
                        <option value="">Select Category</option>
                        <option value="Shirts">Shirts</option>
                        <option value="Sarees">Sarees</option>
                        <option value="Dresses">Dresses</option>
                        <option value="Accessories">Accessories</option>
                        <option value="Fabrics">Fabrics</option>
                        <option value="Other">Other</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="quantity">Quantity:</label>
                    <input type="number" id="quantity" min="1" required>
                </div>
                <div class="form-group">
                    <label for="unit_price">Unit Price (₹):</label>
                    <input type="number" id="unit_price" step="0.01" required>
                </div>
                <div class="form-group">
                    <label for="customer_name">Customer Name:</label>
                    <input type="text" id="customer_name">
                </div>
                <button type="submit">Add Sale</button>
                <button type="button" class="back-btn" onclick="window.location.href='/'">Back to Dashboard</button>
                <div class="success" id="success"></div>
                <div class="error" id="error"></div>
            </form>
        </div>
        
        <div class="sales-list">
            <h2>Recent Sales</h2>
            <div id="salesList">Loading...</div>
        </div>
    </div>

    <script>
        const token = localStorage.getItem('token');
        if (!token) {
            window.location.href = '/login';
        }

        document.getElementById('salesForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const saleData = {
                product_name: document.getElementById('product_name').value,
                category: document.getElementById('category').value,
                quantity: parseInt(document.getElementById('quantity').value),
                unit_price: parseFloat(document.getElementById('unit_price').value),
                customer_name: document.getElementById('customer_name').value
            };
            
            try {
                const response = await fetch('/api/sales', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    },
                    body: JSON.stringify(saleData)
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    document.getElementById('success').textContent = 'Sale added successfully!';
                    document.getElementById('error').textContent = '';
                    document.getElementById('salesForm').reset();
                    loadSales();
                } else {
                    document.getElementById('error').textContent = data.msg;
                    document.getElementById('success').textContent = '';
                }
            } catch (error) {
                document.getElementById('error').textContent = 'Error adding sale';
                document.getElementById('success').textContent = '';
            }
        });

        async function loadSales() {
            try {
                const response = await fetch('/api/sales', {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                
                if (response.ok) {
                    const sales = await response.json();
                    const salesList = document.getElementById('salesList');
                    
                    if (sales.length === 0) {
                        salesList.innerHTML = '<p>No sales found.</p>';
                    } else {
                        salesList.innerHTML = sales.map(sale => `
                            <div class="sale-item">
                                <strong>${sale.product_name}</strong> - ₹${sale.total_amount}<br>
                                <small>Qty: ${sale.quantity} | Customer: ${sale.customer_name || 'N/A'} | Date: ${sale.date}</small>
                            </div>
                        `).join('');
                    }
                }
            } catch (error) {
                document.getElementById('salesList').innerHTML = '<p>Error loading sales</p>';
            }
        }

        loadSales();
    </script>
</body>
</html>
'''

DASHBOARD_PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Analytics Dashboard - MR.CFO</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; }
        .header { background: #17a2b8; color: white; padding: 1rem; text-align: center; }
        .container { max-width: 1200px; margin: 2rem auto; padding: 0 1rem; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 2rem; margin-bottom: 2rem; }
        .metric-card { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); text-align: center; }
        .metric-value { font-size: 2rem; font-weight: bold; color: #007bff; }
        .metric-label { color: #666; margin-top: 0.5rem; }
        .back-btn { padding: 0.75rem 1.5rem; background: #6c757d; color: white; border: none; border-radius: 4px; cursor: pointer; text-decoration: none; display: inline-block; }
        .refresh-btn { padding: 0.75rem 1.5rem; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; margin-left: 1rem; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Analytics Dashboard</h1>
    </div>
    
    <div class="container">
        <div class="metrics" id="metrics">
            <div class="metric-card">
                <div class="metric-value" id="totalIncome">Loading...</div>
                <div class="metric-label">Total Income</div>
            </div>
            <div class="metric-card">
                <div class="metric-value" id="totalExpenses">Loading...</div>
                <div class="metric-label">Total Expenses</div>
            </div>
            <div class="metric-card">
                <div class="metric-value" id="profit">Loading...</div>
                <div class="metric-label">Profit</div>
            </div>
            <div class="metric-card">
                <div class="metric-value" id="transactions">Loading...</div>
                <div class="metric-label">Total Transactions</div>
            </div>
        </div>
        
        <div style="text-align: center;">
            <a href="/" class="back-btn">Back to Dashboard</a>
            <button class="refresh-btn" onclick="loadDashboard()">Refresh Data</button>
        </div>
    </div>

    <script>
        const token = localStorage.getItem('token');
        if (!token) {
            window.location.href = '/login';
        }

        async function loadDashboard() {
            try {
                const response = await fetch('/api/analytics/dashboard', {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                
                if (response.ok) {
                    const data = await response.json();
                    
                    document.getElementById('totalIncome').textContent = `₹${data.total_income.toLocaleString()}`;
                    document.getElementById('totalExpenses').textContent = `₹${data.total_expenses.toLocaleString()}`;
                    document.getElementById('profit').textContent = `₹${data.profit.toLocaleString()}`;
                    document.getElementById('transactions').textContent = data.total_transactions;
                } else {
                    document.getElementById('totalIncome').textContent = 'Error';
                }
            } catch (error) {
                document.getElementById('totalIncome').textContent = 'Error loading data';
            }
        }

        loadDashboard();
    </script>
</body>
</html>
'''

API_DOCS_PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>API Documentation - MR.CFO</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; }
        .header { background: #6f42c1; color: white; padding: 1rem; text-align: center; }
        .container { max-width: 1200px; margin: 2rem auto; padding: 0 1rem; }
        .section { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 2rem; }
        .endpoint { background: #f8f9fa; padding: 1rem; border-left: 4px solid #007bff; margin: 1rem 0; }
        .method { display: inline-block; padding: 0.25rem 0.5rem; border-radius: 4px; color: white; font-weight: bold; margin-right: 1rem; }
        .get { background: #28a745; }
        .post { background: #007bff; }
        .put { background: #ffc107; color: #000; }
        .delete { background: #dc3545; }
        code { background: #e9ecef; padding: 0.25rem 0.5rem; border-radius: 4px; }
        .back-btn { padding: 0.75rem 1.5rem; background: #6c757d; color: white; border: none; border-radius: 4px; cursor: pointer; text-decoration: none; display: inline-block; }
    </style>
</head>
<body>
    <div class="header">
        <h1>MR.CFO API Documentation</h1>
    </div>
    
    <div class="container">
        <div class="section">
            <h2>Authentication Endpoints</h2>
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/auth/register</code>
                <p>Register a new user with role (admin/biller)</p>
            </div>
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/auth/login</code>
                <p>Login user and get access token</p>
            </div>
        </div>
        
        <div class="section">
            <h2>Expense Management</h2>
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/expenses/advanced</code>
                <p>Add new expense with advanced features</p>
            </div>
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/expenses</code>
                <p>Get all user expenses</p>
            </div>
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/expenses/analytics</code>
                <p>Get expense analytics and insights</p>
            </div>
        </div>
        
        <div class="section">
            <h2>Sales Management</h2>
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/sales</code>
                <p>Add new sale record</p>
            </div>
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/sales</code>
                <p>Get all user sales</p>
            </div>
        </div>
        
        <div class="section">
            <h2>Analytics</h2>
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/analytics/dashboard</code>
                <p>Get complete business dashboard data</p>
            </div>
        </div>
        
        <div class="section">
            <h2>ML Analytics</h2>
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/ml/anomaly-detection</code>
                <p>Detect anomalies in expense data</p>
            </div>
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/ml/revenue-forecast?periods=7</code>
                <p>Forecast future revenue</p>
            </div>
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/ml/expense-forecast?periods=7</code>
                <p>Forecast future expenses</p>
            </div>
        </div>
        
        <div class="section">
            <h2>Invoice Management</h2>
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/invoice/generate</code>
                <p>Generate new invoice</p>
            </div>
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/invoice/list</code>
                <p>Get all invoices</p>
            </div>
        </div>
        
        <div style="text-align: center; margin-top: 2rem;">
            <a href="/" class="back-btn">Back to Dashboard</a>
        </div>
    </div>
</body>
</html>
'''