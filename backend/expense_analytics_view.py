from flask import render_template_string

EXPENSE_ANALYTICS_VIEW = '''
<!DOCTYPE html>
<html>
<head>
    <title>Complete Expense Analytics - MR.CFO</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f8f9fa; }
        .header { background: linear-gradient(135deg, #dc3545, #c82333); color: white; padding: 2rem; text-align: center; }
        .container { max-width: 1400px; margin: 0 auto; padding: 2rem; }
        .summary-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1.5rem; margin-bottom: 2rem; }
        .summary-card { background: white; padding: 1.5rem; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); text-align: center; }
        .summary-value { font-size: 2rem; font-weight: bold; margin-bottom: 0.5rem; color: #dc3545; }
        .summary-label { color: #666; font-size: 0.9rem; }
        .analytics-section { background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 2rem; }
        .section-title { font-size: 1.3rem; font-weight: bold; margin-bottom: 1.5rem; color: #333; border-bottom: 2px solid #dc3545; padding-bottom: 0.5rem; }
        .category-item { display: flex; justify-content: space-between; align-items: center; padding: 1rem; margin: 0.5rem 0; background: #f8f9fa; border-radius: 8px; border-left: 4px solid #dc3545; }
        .category-name { font-weight: bold; }
        .category-stats { text-align: right; }
        .category-amount { font-size: 1.1rem; font-weight: bold; color: #dc3545; }
        .category-details { font-size: 0.8rem; color: #666; }
        .trend-item { display: flex; justify-content: space-between; padding: 0.75rem; margin: 0.25rem 0; border-bottom: 1px solid #eee; }
        .trend-month { font-weight: bold; }
        .trend-amount { color: #dc3545; font-weight: bold; }
        .top-expenses { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }
        .expense-item { padding: 1rem; margin: 0.5rem 0; background: #fff3cd; border-radius: 6px; border-left: 4px solid #ffc107; }
        .expense-amount { font-weight: bold; color: #856404; }
        .expense-details { font-size: 0.9rem; color: #666; margin-top: 0.25rem; }
        .payment-method { display: inline-block; padding: 0.25rem 0.75rem; margin: 0.25rem; background: #007bff; color: white; border-radius: 15px; font-size: 0.8rem; }
        .vendor-item { padding: 0.75rem; margin: 0.5rem 0; background: #e7f3ff; border-radius: 6px; border-left: 4px solid #007bff; }
        .vendor-name { font-weight: bold; color: #0056b3; }
        .vendor-stats { font-size: 0.9rem; color: #666; margin-top: 0.25rem; }
        .loading { text-align: center; padding: 2rem; color: #666; }
        .btn { padding: 0.75rem 1.5rem; background: #007bff; color: white; text-decoration: none; border-radius: 6px; margin: 0.5rem; display: inline-block; }
        .btn:hover { background: #0056b3; }
        .btn-secondary { background: #6c757d; }
        .btn-danger { background: #dc3545; }
        .nav-section { background: white; padding: 1rem; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 2rem; text-align: center; }
        .insights-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }
    </style>
</head>
<body>
    <div class="header">
        <h1>💰 Complete Expense Analytics</h1>
        <p>Comprehensive Analysis of Your Business Expenses</p>
    </div>
    
    <div class="container">
        <div class="nav-section">
            <h3>Expense Analytics Navigation</h3>
            <a href="/expense-form" class="btn">Add New Expense</a>
            <a href="/api/expenses" class="btn">View All Expenses</a>
            <a href="/api/ml/anomaly-detection" class="btn btn-danger">Anomaly Detection</a>
            <a href="/api/ml/expense-forecast" class="btn">Expense Forecast</a>
            <a href="/dashboard" class="btn btn-secondary">Full Dashboard</a>
            <a href="/" class="btn btn-secondary">Back to Main</a>
        </div>
        
        <!-- Summary Metrics -->
        <div class="summary-grid" id="summaryMetrics">
            <div class="summary-card">
                <div class="summary-value" id="totalAmount">Loading...</div>
                <div class="summary-label">Total Expenses</div>
            </div>
            <div class="summary-card">
                <div class="summary-value" id="totalCount">Loading...</div>
                <div class="summary-label">Total Transactions</div>
            </div>
            <div class="summary-card">
                <div class="summary-value" id="averageAmount">Loading...</div>
                <div class="summary-label">Average Amount</div>
            </div>
            <div class="summary-card">
                <div class="summary-value" id="highestExpense">Loading...</div>
                <div class="summary-label">Highest Expense</div>
            </div>
        </div>
        
        <!-- Category Analysis -->
        <div class="analytics-section">
            <h3 class="section-title">📊 Category-wise Analysis</h3>
            <div id="categoryAnalysis" class="loading">Loading category data...</div>
        </div>
        
        <!-- Monthly Trend -->
        <div class="analytics-section">
            <h3 class="section-title">📈 Monthly Expense Trend</h3>
            <div id="monthlyTrend" class="loading">Loading trend data...</div>
        </div>
        
        <!-- Top Expenses and Payment Methods -->
        <div class="insights-grid">
            <div class="analytics-section">
                <h3 class="section-title">🔝 Top 10 Expenses</h3>
                <div id="topExpenses" class="loading">Loading top expenses...</div>
            </div>
            
            <div class="analytics-section">
                <h3 class="section-title">💳 Payment Methods</h3>
                <div id="paymentMethods" class="loading">Loading payment data...</div>
            </div>
        </div>
        
        <!-- Vendor Analysis -->
        <div class="analytics-section">
            <h3 class="section-title">🏪 Vendor Performance Analysis</h3>
            <div id="vendorAnalysis" class="loading">Loading vendor data...</div>
        </div>
        
        <!-- Expense Insights -->
        <div class="analytics-section">
            <h3 class="section-title">🤖 AI-Powered Expense Insights</h3>
            <div id="expenseInsights" class="loading">Loading insights...</div>
        </div>
    </div>
    
    <script>
        const token = localStorage.getItem('token');
        if (!token) {
            window.location.href = '/login';
        }
        
        const headers = { 'Authorization': `Bearer ${token}` };
        
        // Load Complete Expense Analytics
        async function loadExpenseAnalytics() {
            try {
                const response = await fetch('/api/expenses/analytics', { headers });
                if (response.ok) {
                    const data = await response.json();
                    
                    if (data.message) {
                        document.body.innerHTML = `
                            <div style="text-align: center; padding: 4rem;">
                                <h2>${data.message}</h2>
                                <p>Start by adding some expenses to see detailed analytics.</p>
                                <a href="/expense-form" class="btn">Add Your First Expense</a>
                                <a href="/" class="btn btn-secondary">Back to Main</a>
                            </div>
                        `;
                        return;
                    }
                    
                    // Update summary metrics
                    document.getElementById('totalAmount').textContent = '₹' + data.summary.total_amount.toLocaleString();
                    document.getElementById('totalCount').textContent = data.summary.total_count.toLocaleString();
                    document.getElementById('averageAmount').textContent = '₹' + data.summary.average_amount.toLocaleString();
                    document.getElementById('highestExpense').textContent = '₹' + data.summary.highest_expense.toLocaleString();
                    
                    // Category Analysis
                    const categoryDiv = document.getElementById('categoryAnalysis');
                    let categoryHtml = '';
                    
                    Object.entries(data.category_analysis).forEach(([category, stats]) => {
                        categoryHtml += `
                            <div class="category-item">
                                <div>
                                    <div class="category-name">${category}</div>
                                    <div class="category-details">${stats.count} transactions • Avg: ₹${stats.average.toLocaleString()}</div>
                                </div>
                                <div class="category-stats">
                                    <div class="category-amount">₹${stats.total.toLocaleString()}</div>
                                    <div class="category-details">${stats.percentage}% of total</div>
                                </div>
                            </div>
                        `;
                    });
                    categoryDiv.innerHTML = categoryHtml;
                    
                    // Monthly Trend
                    const trendDiv = document.getElementById('monthlyTrend');
                    let trendHtml = '';
                    
                    Object.entries(data.monthly_trend).forEach(([month, amount]) => {
                        trendHtml += `
                            <div class="trend-item">
                                <span class="trend-month">${month}</span>
                                <span class="trend-amount">₹${amount.toLocaleString()}</span>
                            </div>
                        `;
                    });
                    trendDiv.innerHTML = trendHtml;
                    
                    // Top Expenses
                    const topExpensesDiv = document.getElementById('topExpenses');
                    let topExpensesHtml = '';
                    
                    data.top_expenses.forEach((expense, index) => {
                        topExpensesHtml += `
                            <div class="expense-item">
                                <div class="expense-amount">#${index + 1} - ₹${expense.amount.toLocaleString()}</div>
                                <div class="expense-details">
                                    <strong>${expense.description}</strong><br>
                                    Category: ${expense.category} | Date: ${expense.date}
                                </div>
                            </div>
                        `;
                    });
                    topExpensesDiv.innerHTML = topExpensesHtml;
                    
                    // Payment Methods
                    const paymentDiv = document.getElementById('paymentMethods');
                    let paymentHtml = '';
                    
                    Object.entries(data.payment_methods).forEach(([method, amount]) => {
                        const percentage = (amount / data.summary.total_amount * 100).toFixed(1);
                        paymentHtml += `
                            <div style="margin: 1rem 0;">
                                <span class="payment-method">${method}</span>
                                <div style="margin-top: 0.5rem;">
                                    <strong>₹${amount.toLocaleString()}</strong> (${percentage}%)
                                </div>
                            </div>
                        `;
                    });
                    paymentDiv.innerHTML = paymentHtml;
                    
                    // Vendor Analysis
                    const vendorDiv = document.getElementById('vendorAnalysis');
                    let vendorHtml = '';
                    
                    if (Object.keys(data.vendor_analysis).length > 0) {
                        Object.entries(data.vendor_analysis).forEach(([vendor, stats]) => {
                            vendorHtml += `
                                <div class="vendor-item">
                                    <div class="vendor-name">${vendor}</div>
                                    <div class="vendor-stats">
                                        Total: ₹${stats.total.toLocaleString()} | 
                                        Transactions: ${stats.count} | 
                                        Average: ₹${stats.average.toLocaleString()}
                                    </div>
                                </div>
                            `;
                        });
                    } else {
                        vendorHtml = '<p>No vendor data available. Add vendor information to your expenses for detailed analysis.</p>';
                    }
                    vendorDiv.innerHTML = vendorHtml;
                    
                } else {
                    throw new Error('Failed to load expense analytics');
                }
            } catch (error) {
                console.error('Error loading expense analytics:', error);
                document.getElementById('categoryAnalysis').innerHTML = '<p>Error loading analytics data</p>';
            }
        }
        
        // Load AI Insights
        async function loadExpenseInsights() {
            try {
                const response = await fetch('/api/ml/business-insights', { headers });
                if (response.ok) {
                    const data = await response.json();
                    const insightsDiv = document.getElementById('expenseInsights');
                    
                    if (data.insights && data.insights.length > 0) {
                        let html = '';
                        data.insights.forEach(insight => {
                            if (insight.type === 'expense_risk' || insight.type.includes('expense')) {
                                html += `
                                    <div class="expense-item">
                                        <div class="expense-amount">💡 ${insight.message}</div>
                                        <div class="expense-details">
                                            <strong>Recommended Action:</strong> ${insight.action}<br>
                                            <strong>Priority:</strong> ${insight.priority}
                                        </div>
                                    </div>
                                `;
                            }
                        });
                        
                        if (html === '') {
                            html = '<div class="expense-item"><div class="expense-amount">✅ Your expense patterns look healthy!</div><div class="expense-details">No immediate concerns detected in your spending patterns.</div></div>';
                        }
                        
                        insightsDiv.innerHTML = html;
                    } else {
                        insightsDiv.innerHTML = '<div class="expense-item"><div class="expense-amount">📊 Analyzing your expense patterns...</div><div class="expense-details">More insights will be available as you add more expense data.</div></div>';
                    }
                }
            } catch (error) {
                console.error('Error loading expense insights:', error);
                document.getElementById('expenseInsights').innerHTML = '<p>Error loading insights</p>';
            }
        }
        
        // Initialize the page
        async function initializePage() {
            await loadExpenseAnalytics();
            await loadExpenseInsights();
        }
        
        initializePage();
    </script>
</body>
</html>
'''

def get_expense_analytics_view():
    return EXPENSE_ANALYTICS_VIEW