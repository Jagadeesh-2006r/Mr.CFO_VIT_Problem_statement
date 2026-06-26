// Frontend Integration Examples for Textile Boutique Backend

// API Base URL
const API_BASE = 'https://your-api-gateway-url.amazonaws.com/prod';

// Authentication
class AuthService {
/*************  ✨ Windsurf Command 🌟  *************/
    /**
     * Logs in a user and stores the access token in local storage.
     * @param {string} email The email address of the user.
     * @param {string} password The password of the user.
     * @returns {Promise<Object>} An object with the access token and the user's email.
     */
    static async login(email, password) {
        const response = await fetch(`${API_BASE}/api/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        const data = await response.json();
        if (data.access_token) {
            localStorage.setItem('token', data.access_token);
        }
        return data;
    
/*******  23a48a78-c76a-49c7-97a3-d98dc13da82a  *******/}

    static getToken() {
        return localStorage.getItem('token');
    }

    static getHeaders() {
        return {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${this.getToken()}`
        };
    }
}

// Expense Management
class ExpenseService {
    static async addExpense(expenseData) {
        const response = await fetch(`${API_BASE}/api/expenses`, {
            method: 'POST',
            headers: AuthService.getHeaders(),
            body: JSON.stringify(expenseData)
        });
        return response.json();
    }

    static async getExpenses() {
        const response = await fetch(`${API_BASE}/api/expenses`, {
            headers: AuthService.getHeaders()
        });
        return response.json();
    }
}

// Sales Management
class SalesService {
    static async addSale(saleData) {
        const response = await fetch(`${API_BASE}/api/sales`, {
            method: 'POST',
            headers: AuthService.getHeaders(),
            body: JSON.stringify(saleData)
        });
        return response.json();
    }

    static async getSales() {
        const response = await fetch(`${API_BASE}/api/sales`, {
            headers: AuthService.getHeaders()
        });
        return response.json();
    }
}

// Analytics Service
class AnalyticsService {
    static async getExpenseChart() {
        const response = await fetch(`${API_BASE}/api/analytics/expense-chart`, {
            headers: AuthService.getHeaders()
        });
        return response.json();
    }

    static async getIncomeChart() {
        const response = await fetch(`${API_BASE}/api/analytics/income-chart`, {
            headers: AuthService.getHeaders()
        });
        return response.json();
    }

    static async getDashboard() {
        const response = await fetch(`${API_BASE}/api/analytics/dashboard`, {
            headers: AuthService.getHeaders()
        });
        return response.json();
    }
}

// Chart.js Integration Examples
class ChartRenderer {
    static renderPieChart(canvasId, chartData) {
        const ctx = document.getElementById(canvasId).getContext('2d');
        new Chart(ctx, {
            type: 'pie',
            data: {
                labels: chartData.pie_chart.labels,
                datasets: [{
                    data: chartData.pie_chart.data,
                    backgroundColor: [
                        '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0',
                        '#9966FF', '#FF9F40', '#FF6384', '#C9CBCF'
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' },
                    title: { display: true, text: 'Expense Distribution' }
                }
            }
        });
    }

    static renderLineChart(canvasId, chartData) {
        const ctx = document.getElementById(canvasId).getContext('2d');
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: chartData.line_chart.labels,
                datasets: [{
                    label: 'Monthly Trend',
                    data: chartData.line_chart.data,
                    borderColor: '#36A2EB',
                    backgroundColor: 'rgba(54, 162, 235, 0.1)',
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: { display: true, text: 'Monthly Trends' }
                },
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });
    }
}

// Dashboard Component Example
class Dashboard {
    static async loadDashboard() {
        try {
            // Load dashboard data
            const dashboardData = await AnalyticsService.getDashboard();
            
            // Update dashboard metrics
            document.getElementById('total-income').textContent = `₹${dashboardData.total_income.toLocaleString()}`;
            document.getElementById('total-expenses').textContent = `₹${dashboardData.total_expenses.toLocaleString()}`;
            document.getElementById('profit').textContent = `₹${dashboardData.profit.toLocaleString()}`;
            document.getElementById('monthly-profit').textContent = `₹${dashboardData.monthly_profit.toLocaleString()}`;

            // Load charts
            const expenseChart = await AnalyticsService.getExpenseChart();
            const incomeChart = await AnalyticsService.getIncomeChart();

            ChartRenderer.renderPieChart('expense-pie-chart', expenseChart);
            ChartRenderer.renderPieChart('income-pie-chart', incomeChart);
            ChartRenderer.renderLineChart('expense-line-chart', expenseChart);
            ChartRenderer.renderLineChart('income-line-chart', incomeChart);

        } catch (error) {
            console.error('Error loading dashboard:', error);
        }
    }
}

// Usage Examples
document.addEventListener('DOMContentLoaded', function() {
    // Load dashboard on page load
    Dashboard.loadDashboard();

    // Add expense form handler
    document.getElementById('expense-form').addEventListener('submit', async function(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        const expenseData = {
            category: formData.get('category'),
            description: formData.get('description'),
            amount: parseFloat(formData.get('amount')),
            payment_method: formData.get('payment_method'),
            date: formData.get('date')
        };

        try {
            await ExpenseService.addExpense(expenseData);
            alert('Expense added successfully!');
            Dashboard.loadDashboard(); // Refresh dashboard
        } catch (error) {
            alert('Error adding expense');
        }
    });

    // Add sale form handler
    document.getElementById('sale-form').addEventListener('submit', async function(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        const saleData = {
            product_name: formData.get('product_name'),
            category: formData.get('category'),
            quantity: parseInt(formData.get('quantity')),
            unit_price: parseFloat(formData.get('unit_price')),
            customer_name: formData.get('customer_name'),
            payment_method: formData.get('payment_method'),
            date: formData.get('date')
        };

        try {
            await SalesService.addSale(saleData);
            alert('Sale added successfully!');
            Dashboard.loadDashboard(); // Refresh dashboard
        } catch (error) {
            alert('Error adding sale');
        }
    });
});