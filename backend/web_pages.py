# HTML templates for all web pages

LOGIN_PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Login - MR.CFO</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; display: flex; justify-content: center; align-items: center; min-height: 100vh; }
        .container { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); width: 100%; max-width: 400px; }
        h2 { text-align: center; margin-bottom: 1.5rem; color: #333; }
        .form-group { margin-bottom: 1rem; }
        label { display: block; margin-bottom: 0.5rem; color: #555; }
        input { width: 100%; padding: 0.75rem; border: 1px solid #ddd; border-radius: 4px; font-size: 1rem; }
        button { width: 100%; padding: 0.75rem; background: #007bff; color: white; border: none; border-radius: 4px; font-size: 1rem; cursor: pointer; }
        button:hover { background: #0056b3; }
        .link { text-align: center; margin-top: 1rem; }
        .link a { color: #007bff; text-decoration: none; }
        .error { color: red; margin-top: 0.5rem; }
        .success { color: green; margin-top: 0.5rem; }
    </style>
</head>
<body>
    <div class="container">
        <h2>Login to MR.CFO</h2>
        <form id="loginForm">
            <div class="form-group">
                <label for="email">Email:</label>
                <input type="email" id="email" required>
            </div>
            <div class="form-group">
                <label for="password">Password:</label>
                <input type="password" id="password" required>
            </div>
            <button type="submit">Login</button>
            <div class="error" id="error"></div>
            <div class="success" id="success"></div>
        </form>
        <div class="link">
            <a href="/register">Don't have an account? Sign up</a><br>
            <a href="/">Back to Dashboard</a>
        </div>
    </div>

    <script>
        document.getElementById('loginForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            
            try {
                const response = await fetch('/api/auth/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    localStorage.setItem('token', data.access_token);
                    localStorage.setItem('role', data.role);
                    localStorage.setItem('name', data.name);
                    
                    document.getElementById('success').textContent = 'Login successful! Redirecting...';
                    setTimeout(() => window.location.href = '/dashboard', 1000);
                } else {
                    document.getElementById('error').textContent = data.msg;
                }
            } catch (error) {
                document.getElementById('error').textContent = 'Login failed';
            }
        });
    </script>
</body>
</html>
'''

REGISTER_PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Register - MR.CFO</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; display: flex; justify-content: center; align-items: center; min-height: 100vh; }
        .container { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); width: 100%; max-width: 400px; }
        h2 { text-align: center; margin-bottom: 1.5rem; color: #333; }
        .form-group { margin-bottom: 1rem; }
        label { display: block; margin-bottom: 0.5rem; color: #555; }
        input, select { width: 100%; padding: 0.75rem; border: 1px solid #ddd; border-radius: 4px; font-size: 1rem; }
        button { width: 100%; padding: 0.75rem; background: #28a745; color: white; border: none; border-radius: 4px; font-size: 1rem; cursor: pointer; }
        button:hover { background: #218838; }
        .link { text-align: center; margin-top: 1rem; }
        .link a { color: #007bff; text-decoration: none; }
        .error { color: red; margin-top: 0.5rem; }
        .success { color: green; margin-top: 0.5rem; }
    </style>
</head>
<body>
    <div class="container">
        <h2>Register for MR.CFO</h2>
        <form id="registerForm">
            <div class="form-group">
                <label for="name">Full Name:</label>
                <input type="text" id="name" required>
            </div>
            <div class="form-group">
                <label for="email">Email:</label>
                <input type="email" id="email" required>
            </div>
            <div class="form-group">
                <label for="password">Password:</label>
                <input type="password" id="password" required>
            </div>
            <div class="form-group">
                <label for="role">Role:</label>
                <select id="role" required>
                    <option value="">Select Role</option>
                    <option value="admin">Admin</option>
                    <option value="biller">Biller</option>
                </select>
            </div>
            <button type="submit">Register</button>
            <div class="error" id="error"></div>
            <div class="success" id="success"></div>
        </form>
        <div class="link">
            <a href="/login">Already have an account? Login</a><br>
            <a href="/">Back to Dashboard</a>
        </div>
    </div>

    <script>
        document.getElementById('registerForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const name = document.getElementById('name').value;
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            const role = document.getElementById('role').value;
            
            try {
                const response = await fetch('/api/auth/register', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, email, password, role })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    document.getElementById('success').textContent = 'Registration successful! Please login.';
                    document.getElementById('error').textContent = '';
                    setTimeout(() => window.location.href = '/login', 2000);
                } else {
                    document.getElementById('error').textContent = data.msg;
                    document.getElementById('success').textContent = '';
                }
            } catch (error) {
                document.getElementById('error').textContent = 'Registration failed';
                document.getElementById('success').textContent = '';
            }
        });
    </script>
</body>
</html>
'''

EXPENSE_PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Expense Management - MR.CFO</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; }
        .header { background: #007bff; color: white; padding: 1rem; text-align: center; }
        .container { max-width: 1200px; margin: 2rem auto; padding: 0 1rem; }
        .form-section { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 2rem; }
        .form-group { margin-bottom: 1rem; }
        label { display: block; margin-bottom: 0.5rem; color: #555; font-weight: bold; }
        input, select, textarea { width: 100%; padding: 0.75rem; border: 1px solid #ddd; border-radius: 4px; }
        button { padding: 0.75rem 1.5rem; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; margin-right: 1rem; }
        button:hover { background: #0056b3; }
        .back-btn { background: #6c757d; }
        .back-btn:hover { background: #545b62; }
        .expense-list { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .expense-item { border-bottom: 1px solid #eee; padding: 1rem 0; }
        .success { color: green; margin-top: 1rem; }
        .error { color: red; margin-top: 1rem; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Expense Management</h1>
    </div>
    
    <div class="container">
        <div class="form-section">
            <h2>Add New Expense</h2>
            <form id="expenseForm">
                <div class="form-group">
                    <label for="description">Description:</label>
                    <input type="text" id="description" required>
                </div>
                <div class="form-group">
                    <label for="amount">Amount (₹):</label>
                    <input type="number" id="amount" step="0.01" required>
                </div>
                <div class="form-group">
                    <label for="category">Category:</label>
                    <select id="category" required>
                        <option value="">Select Category</option>
                        <option value="Materials">Materials</option>
                        <option value="Labor">Labor</option>
                        <option value="Equipment">Equipment</option>
                        <option value="Utilities">Utilities</option>
                        <option value="Marketing">Marketing</option>
                        <option value="Office">Office</option>
                        <option value="Other">Other</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="payment_method">Payment Method:</label>
                    <select id="payment_method">
                        <option value="Cash">Cash</option>
                        <option value="Card">Card</option>
                        <option value="Bank Transfer">Bank Transfer</option>
                        <option value="UPI">UPI</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="vendor">Vendor:</label>
                    <input type="text" id="vendor">
                </div>
                <button type="submit">Add Expense</button>
                <button type="button" class="back-btn" onclick="window.location.href='/'">Back to Dashboard</button>
                <div class="success" id="success"></div>
                <div class="error" id="error"></div>
            </form>
        </div>
        
        <div class="expense-list">
            <h2>Recent Expenses</h2>
            <div id="expensesList">Loading...</div>
        </div>
    </div>

    <script>
        const token = localStorage.getItem('token');
        if (!token) {
            window.location.href = '/login';
        }

        document.getElementById('expenseForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const expenseData = {
                description: document.getElementById('description').value,
                amount: parseFloat(document.getElementById('amount').value),
                category: document.getElementById('category').value,
                payment_method: document.getElementById('payment_method').value,
                vendor: document.getElementById('vendor').value
            };
            
            try {
                const response = await fetch('/api/expenses/advanced', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    },
                    body: JSON.stringify(expenseData)
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    document.getElementById('success').textContent = 'Expense added successfully!';
                    document.getElementById('error').textContent = '';
                    document.getElementById('expenseForm').reset();
                    loadExpenses();
                } else {
                    document.getElementById('error').textContent = data.msg;
                    document.getElementById('success').textContent = '';
                }
            } catch (error) {
                document.getElementById('error').textContent = 'Error adding expense';
                document.getElementById('success').textContent = '';
            }
        });

        async function loadExpenses() {
            try {
                const response = await fetch('/api/expenses', {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                
                if (response.ok) {
                    const expenses = await response.json();
                    const expensesList = document.getElementById('expensesList');
                    
                    if (expenses.length === 0) {
                        expensesList.innerHTML = '<p>No expenses found.</p>';
                    } else {
                        expensesList.innerHTML = expenses.map(expense => `
                            <div class="expense-item">
                                <strong>${expense.description}</strong> - ₹${expense.amount}<br>
                                <small>Category: ${expense.category} | Date: ${expense.date}</small>
                            </div>
                        `).join('');
                    }
                }
            } catch (error) {
                document.getElementById('expensesList').innerHTML = '<p>Error loading expenses</p>';
            }
        }

        loadExpenses();
    </script>
</body>
</html>
'''

INVOICE_PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Invoice Generator - MR.CFO</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; }
        .header { background: #007bff; color: white; padding: 1rem; text-align: center; }
        .container { max-width: 800px; margin: 2rem auto; padding: 0 1rem; }
        .form-section { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .form-group { margin-bottom: 1rem; }
        label { display: block; margin-bottom: 0.5rem; color: #555; font-weight: bold; }
        input, select { width: 100%; padding: 0.75rem; border: 1px solid #ddd; border-radius: 4px; }
        button { padding: 0.75rem 1.5rem; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; margin-right: 1rem; }
        button:hover { background: #0056b3; }
        .back-btn { background: #6c757d; }
        .item-row { border: 1px solid #ddd; padding: 1rem; margin: 1rem 0; border-radius: 4px; }
        .result { margin-top: 2rem; padding: 1.5rem; background: #d4edda; border-radius: 4px; }
        .error { color: red; margin-top: 1rem; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Invoice Generator</h1>
    </div>
    
    <div class="container">
        <div class="form-section">
            <form id="invoiceForm">
                <div class="form-group">
                    <label>Customer Name:</label>
                    <input type="text" id="customerName" required>
                </div>
                
                <div class="form-group">
                    <label>Customer Phone:</label>
                    <input type="tel" id="customerPhone">
                </div>
                
                <div class="form-group">
                    <label>Payment Method:</label>
                    <select id="paymentMethod">
                        <option value="Cash">Cash</option>
                        <option value="Card">Card</option>
                        <option value="UPI">UPI</option>
                        <option value="Bank Transfer">Bank Transfer</option>
                    </select>
                </div>
                
                <h3>Items</h3>
                <div id="itemsContainer">
                    <div class="item-row">
                        <label>Item Name:</label>
                        <input type="text" class="item-name" required>
                        <label>Quantity:</label>
                        <input type="number" class="item-quantity" min="1" required>
                        <label>Price per unit:</label>
                        <input type="number" class="item-price" step="0.01" min="0" required>
                    </div>
                </div>
                
                <button type="button" onclick="addItem()">Add Item</button>
                <button type="submit">Generate Invoice</button>
                <button type="button" class="back-btn" onclick="window.location.href='/'">Back to Dashboard</button>
                
                <div class="error" id="error"></div>
            </form>
            
            <div id="result" style="display:none;"></div>
        </div>
    </div>

    <script>
        function addItem() {
            const container = document.getElementById('itemsContainer');
            const itemRow = document.createElement('div');
            itemRow.className = 'item-row';
            itemRow.innerHTML = `
                <label>Item Name:</label>
                <input type="text" class="item-name" required>
                <label>Quantity:</label>
                <input type="number" class="item-quantity" min="1" required>
                <label>Price per unit:</label>
                <input type="number" class="item-price" step="0.01" min="0" required>
                <button type="button" onclick="this.parentElement.remove()">Remove</button>
            `;
            container.appendChild(itemRow);
        }
        
        document.getElementById('invoiceForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const customerName = document.getElementById('customerName').value;
            const customerPhone = document.getElementById('customerPhone').value;
            const paymentMethod = document.getElementById('paymentMethod').value;
            
            const items = [];
            const itemRows = document.querySelectorAll('.item-row');
            
            itemRows.forEach(row => {
                const name = row.querySelector('.item-name').value;
                const quantity = parseInt(row.querySelector('.item-quantity').value);
                const price = parseFloat(row.querySelector('.item-price').value);
                
                if (name && quantity && price) {
                    items.push({ name, quantity, price });
                }
            });
            
            if (items.length === 0) {
                document.getElementById('error').textContent = 'Please add at least one item';
                return;
            }
            
            try {
                const response = await fetch('/api/invoice/generate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        customer_name: customerName,
                        customer_phone: customerPhone,
                        payment_method: paymentMethod,
                        items: items
                    })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    document.getElementById('result').innerHTML = `
                        <div class="result">
                            <h3>Invoice Generated Successfully!</h3>
                            <p><strong>Invoice ID:</strong> ${result.invoice_id}</p>
                            <p><strong>Customer:</strong> ${customerName}</p>
                            <p><strong>Subtotal:</strong> ₹${result.subtotal.toFixed(2)}</p>
                            <p><strong>Tax (18%):</strong> ₹${result.tax.toFixed(2)}</p>
                            <p><strong>Total:</strong> ₹${result.total.toFixed(2)}</p>
                            <p><strong>Date:</strong> ${new Date().toLocaleDateString()}</p>
                        </div>
                    `;
                    document.getElementById('result').style.display = 'block';
                    document.getElementById('error').textContent = '';
                } else {
                    document.getElementById('error').textContent = 'Error generating invoice: ' + result.error;
                }
            } catch (error) {
                document.getElementById('error').textContent = 'Error: ' + error.message;
            }
        });
    </script>
</body>
</html>
'''