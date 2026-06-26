from flask import render_template_string

COMPLETE_ANALYTICS_DASHBOARD = '''
<!DOCTYPE html>
<html>
<head>
    <title>Complete Analytics Dashboard - MR.CFO</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f8f9fa; }
        .header { background: linear-gradient(135deg, #007bff, #0056b3); color: white; padding: 2rem; text-align: center; }
        .container { max-width: 1400px; margin: 0 auto; padding: 2rem; }
        .metrics-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1.5rem; margin-bottom: 2rem; }
        .metric-card { background: white; padding: 1.5rem; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); text-align: center; }
        .metric-value { font-size: 2.5rem; font-weight: bold; margin-bottom: 0.5rem; }
        .metric-label { color: #666; font-size: 0.9rem; }
        .revenue { color: #28a745; }
        .expense { color: #dc3545; }
        .profit { color: #007bff; }
        .growth { color: #17a2b8; }
        .charts-section { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-bottom: 2rem; }
        .chart-card { background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        .chart-title { font-size: 1.2rem; font-weight: bold; margin-bottom: 1rem; color: #333; }
        .insights-section { background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 2rem; }
        .insight-item { padding: 1rem; margin: 0.5rem 0; border-left: 4px solid #007bff; background: #f8f9fa; border-radius: 4px; }
        .alert-high { border-left-color: #dc3545; }
        .alert-medium { border-left-color: #ffc107; }
        .alert-low { border-left-color: #28a745; }
        .loading { text-align: center; padding: 2rem; color: #666; }
        .btn { padding: 0.75rem 1.5rem; background: #007bff; color: white; text-decoration: none; border-radius: 6px; margin: 0.5rem; display: inline-block; }
        .btn:hover { background: #0056b3; }
        .btn-secondary { background: #6c757d; }
        .btn-success { background: #28a745; }
        .btn-danger { background: #dc3545; }
        .analytics-nav { background: white; padding: 1rem; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 2rem; text-align: center; }
        .forecast-section { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-bottom: 2rem; }
        .forecast-card { background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        .forecast-item { display: flex; justify-content: space-between; padding: 0.5rem 0; border-bottom: 1px solid #eee; }
        .anomaly-section { background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        .anomaly-item { padding: 1rem; margin: 0.5rem 0; border-radius: 6px; background: #fff3cd; border: 1px solid #ffeaa7; }
        .anomaly-critical { background: #f8d7da; border-color: #f5c6cb; }
        .anomaly-high { background: #fff3cd; border-color: #ffeaa7; }
        .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-bottom: 2rem; }
        .kpi-card { background: white; padding: 1rem; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center; }
        .kpi-value { font-size: 1.8rem; font-weight: bold; margin-bottom: 0.25rem; }
        .kpi-label { color: #666; font-size: 0.8rem; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🏪 Complete Analytics Dashboard</h1>
        <p>Real-time Business Intelligence & Performance Metrics</p>
    </div>
    
    <div class="container">
        <div class="analytics-nav">
            <h3>Analytics Navigation</h3>
            <a href="/api/analytics/business-overview" class="btn">Business Overview</a>
            <a href="/api/analytics/advanced-charts" class="btn">Advanced Charts</a>
            <a href="/api/expenses/analytics" class="btn">Expense Analytics</a>
            <a href="/api/analytics/kpi-dashboard" class="btn">KPI Dashboard</a>
            <a href="/api/analytics/predictive-insights" class="btn btn-success">Predictive Insights</a>
            <a href="/api/ml/anomaly-detection" class="btn btn-danger">Anomaly Detection</a>
            <a href="/" class="btn btn-secondary">Back to Main</a>
        </div>
        
        <!-- Key Metrics -->
        <div class="metrics-grid" id="keyMetrics">
            <div class="metric-card">
                <div class="metric-value revenue" id="totalRevenue">Loading...</div>
                <div class="metric-label">Total Revenue</div>
            </div>
            <div class="metric-card">
                <div class="metric-value expense" id="totalExpenses">Loading...</div>
                <div class="metric-label">Total Expenses</div>
            </div>
            <div class="metric-card">
                <div class="metric-value profit" id="grossProfit">Loading...</div>
                <div class="metric-label">Gross Profit</div>
            </div>
            <div class="metric-card">
                <div class="metric-value growth" id="profitMargin">Loading...</div>
                <div class="metric-label">Profit Margin %</div>
            </div>
        </div>
        
        <!-- KPI Dashboard -->
        <div class="insights-section">
            <h3 class="chart-title">📊 Key Performance Indicators</h3>
            <div class="kpi-grid" id="kpiGrid">
                <div class="loading">Loading KPI data...</div>
            </div>
        </div>
        
        <!-- Forecasting Section -->
        <div class="forecast-section">
            <div class="forecast-card">
                <h3 class="chart-title">📈 Revenue Forecast (Next 7 Days)</h3>
                <div id="revenueForecast" class="loading">Loading forecast...</div>
            </div>
            <div class="forecast-card">
                <h3 class="chart-title">💰 Expense Forecast (Next 7 Days)</h3>
                <div id="expenseForecast" class="loading">Loading forecast...</div>
            </div>
        </div>
        
        <!-- Charts Section -->
        <div class="charts-section">
            <div class="chart-card">
                <h3 class="chart-title">📊 Monthly Profit Trend</h3>
                <div id="profitChart" class="loading">Loading chart data...</div>
            </div>
            <div class="chart-card">
                <h3 class="chart-title">🥧 Expense Categories</h3>
                <div id="categoryChart" class="loading">Loading chart data...</div>
            </div>
        </div>
        
        <!-- Anomaly Detection -->
        <div class="anomaly-section">
            <h3 class="chart-title">🚨 Anomaly Detection & Risk Assessment</h3>
            <div id="anomalies" class="loading">Loading anomaly data...</div>
        </div>
        
        <!-- Business Insights -->
        <div class="insights-section">
            <h3 class="chart-title">🤖 AI-Powered Business Insights</h3>
            <div id="businessInsights" class="loading">Loading insights...</div>
        </div>
        
        <!-- Predictive Insights -->
        <div class="insights-section">
            <h3 class="chart-title">🔮 Predictive Analytics</h3>
            <div id="predictiveInsights" class="loading">Loading predictions...</div>
        </div>
    </div>
    
    <script>
        const token = localStorage.getItem('token');
        if (!token) {
            window.location.href = '/login';
        }
        
        const headers = { 'Authorization': `Bearer ${token}` };
        
        // Load Business Overview
        async function loadBusinessOverview() {
            try {
                const response = await fetch('/api/analytics/business-overview', { headers });
                if (response.ok) {
                    const data = await response.json();
                    const financial = data.financial_summary;
                    
                    document.getElementById('totalRevenue').textContent = '₹' + financial.total_revenue.toLocaleString();
                    document.getElementById('totalExpenses').textContent = '₹' + financial.total_expenses.toLocaleString();
                    document.getElementById('grossProfit').textContent = '₹' + financial.gross_profit.toLocaleString();
                    document.getElementById('profitMargin').textContent = financial.profit_margin.toFixed(1) + '%';
                }
            } catch (error) {
                console.error('Error loading business overview:', error);
            }
        }
        
        // Load KPI Dashboard
        async function loadKPIDashboard() {
            try {
                const response = await fetch('/api/analytics/kpi-dashboard', { headers });
                if (response.ok) {
                    const data = await response.json();
                    const kpiGrid = document.getElementById('kpiGrid');
                    
                    kpiGrid.innerHTML = `
                        <div class="kpi-card">
                            <div class="kpi-value revenue">₹${data.financial_kpis.total_revenue.toLocaleString()}</div>
                            <div class="kpi-label">Total Revenue</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value">${data.customer_kpis.unique_customers}</div>
                            <div class="kpi-label">Unique Customers</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value">₹${data.customer_kpis.average_order_value.toLocaleString()}</div>
                            <div class="kpi-label">Avg Order Value</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value growth">${data.growth_kpis.monthly_growth_rate.toFixed(1)}%</div>
                            <div class="kpi-label">Growth Rate</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value">${data.operational_kpis.total_transactions}</div>
                            <div class="kpi-label">Total Transactions</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value">${data.operational_kpis.expense_ratio.toFixed(1)}%</div>
                            <div class="kpi-label">Expense Ratio</div>
                        </div>
                    `;
                }
            } catch (error) {
                console.error('Error loading KPI dashboard:', error);
            }
        }
        
        // Load Revenue Forecast
        async function loadRevenueForecast() {
            try {
                const response = await fetch('/api/ml/revenue-forecast?periods=7', { headers });
                if (response.ok) {
                    const data = await response.json();
                    const forecastDiv = document.getElementById('revenueForecast');
                    
                    if (data.forecast && data.forecast.length > 0) {
                        let html = `<div style="margin-bottom: 1rem;"><strong>Trend: ${data.trend}</strong> (${data.trend_rate}%)</div>`;
                        
                        data.forecast.forEach(item => {
                            html += `
                                <div class="forecast-item">
                                    <span>${item.date}</span>
                                    <span>₹${item.predicted_amount.toLocaleString()} (${(item.confidence * 100).toFixed(0)}%)</span>
                                </div>
                            `;
                        });
                        
                        forecastDiv.innerHTML = html;
                    } else {
                        forecastDiv.innerHTML = '<p>Insufficient data for forecasting</p>';
                    }
                }
            } catch (error) {
                console.error('Error loading revenue forecast:', error);
                document.getElementById('revenueForecast').innerHTML = '<p>Error loading forecast</p>';
            }
        }
        
        // Load Expense Forecast
        async function loadExpenseForecast() {
            try {
                const response = await fetch('/api/ml/expense-forecast?periods=7', { headers });
                if (response.ok) {
                    const data = await response.json();
                    const forecastDiv = document.getElementById('expenseForecast');
                    
                    if (data.forecast && data.forecast.length > 0) {
                        let html = `<div style="margin-bottom: 1rem;"><strong>Trend: ${data.trend}</strong> (${data.trend_rate}%)</div>`;
                        
                        data.forecast.forEach(item => {
                            html += `
                                <div class="forecast-item">
                                    <span>${item.date}</span>
                                    <span>₹${item.predicted_amount.toLocaleString()} (${(item.confidence * 100).toFixed(0)}%)</span>
                                </div>
                            `;
                        });
                        
                        if (data.budget_recommendations && data.budget_recommendations.length > 0) {
                            html += '<div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #eee;"><strong>Budget Recommendations:</strong>';
                            data.budget_recommendations.forEach(rec => {
                                html += `<div style="margin: 0.5rem 0; padding: 0.5rem; background: #f8f9fa; border-radius: 4px;">${rec.message}</div>`;
                            });
                            html += '</div>';
                        }
                        
                        forecastDiv.innerHTML = html;
                    } else {
                        forecastDiv.innerHTML = '<p>Insufficient data for forecasting</p>';
                    }
                }
            } catch (error) {
                console.error('Error loading expense forecast:', error);
                document.getElementById('expenseForecast').innerHTML = '<p>Error loading forecast</p>';
            }
        }
        
        // Load Advanced Charts
        async function loadAdvancedCharts() {
            try {
                const response = await fetch('/api/analytics/advanced-charts', { headers });
                if (response.ok) {
                    const data = await response.json();
                    
                    // Profit Trend Chart
                    if (data.profit_trend) {
                        const profitChart = document.getElementById('profitChart');
                        let html = '<div style="margin-bottom: 1rem;">Monthly Performance:</div>';
                        
                        data.profit_trend.labels.forEach((month, index) => {
                            const revenue = data.profit_trend.datasets[0].data[index];
                            const expenses = data.profit_trend.datasets[1].data[index];
                            const profit = data.profit_trend.datasets[2].data[index];
                            
                            html += `
                                <div class="forecast-item">
                                    <span>${month}</span>
                                    <span>P: ₹${profit.toLocaleString()} | R: ₹${revenue.toLocaleString()} | E: ₹${expenses.toLocaleString()}</span>
                                </div>
                            `;
                        });
                        
                        profitChart.innerHTML = html;
                    }
                    
                    // Category Chart
                    if (data.expense_categories) {
                        const categoryChart = document.getElementById('categoryChart');
                        let html = '<div style="margin-bottom: 1rem;">Expense Breakdown:</div>';
                        
                        data.expense_categories.labels.forEach((category, index) => {
                            const amount = data.expense_categories.data[index];
                            const percentage = (amount / data.expense_categories.data.reduce((a, b) => a + b, 0) * 100).toFixed(1);
                            
                            html += `
                                <div class="forecast-item">
                                    <span>${category}</span>
                                    <span>₹${amount.toLocaleString()} (${percentage}%)</span>
                                </div>
                            `;
                        });
                        
                        categoryChart.innerHTML = html;
                    }
                }
            } catch (error) {
                console.error('Error loading charts:', error);
            }
        }
        
        // Load Anomaly Detection
        async function loadAnomalies() {
            try {
                const response = await fetch('/api/ml/anomaly-detection', { headers });
                if (response.ok) {
                    const data = await response.json();
                    const anomaliesDiv = document.getElementById('anomalies');
                    
                    if (data.anomalies && data.anomalies.length > 0) {
                        let html = `
                            <div style="margin-bottom: 1rem;">
                                <strong>Risk Score: ${data.risk_score}/100</strong> | 
                                Found ${data.anomaly_count} anomalies out of ${data.total_records} records (${data.anomaly_rate}%)
                            </div>
                        `;
                        
                        data.anomalies.forEach(anomaly => {
                            const severityClass = anomaly.severity === 'critical' ? 'anomaly-critical' : 'anomaly-high';
                            html += `
                                <div class="anomaly-item ${severityClass}">
                                    <strong>${anomaly.description}</strong><br>
                                    Amount: ₹${anomaly.amount.toLocaleString()} | 
                                    Date: ${anomaly.date} | 
                                    Severity: ${anomaly.severity} | 
                                    Deviation: ${anomaly.deviation_percent}%
                                </div>
                            `;
                        });
                        
                        if (data.recommendations && data.recommendations.length > 0) {
                            html += '<div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #eee;"><strong>Recommendations:</strong>';
                            data.recommendations.forEach(rec => {
                                html += `<div class="insight-item">${rec.message}</div>`;
                            });
                            html += '</div>';
                        }
                        
                        anomaliesDiv.innerHTML = html;
                    } else {
                        anomaliesDiv.innerHTML = '<div class="insight-item alert-low">✅ No anomalies detected. Your expenses are within normal patterns.</div>';
                    }
                }
            } catch (error) {
                console.error('Error loading anomalies:', error);
                document.getElementById('anomalies').innerHTML = '<p>Error loading anomaly data</p>';
            }
        }
        
        // Load Business Insights
        async function loadBusinessInsights() {
            try {
                const response = await fetch('/api/ml/business-insights', { headers });
                if (response.ok) {
                    const data = await response.json();
                    const insightsDiv = document.getElementById('businessInsights');
                    
                    if (data.insights && data.insights.length > 0) {
                        let html = '';
                        data.insights.forEach(insight => {
                            const alertClass = insight.priority === 'critical' ? 'alert-high' : 
                                             insight.priority === 'high' ? 'alert-medium' : 'alert-low';
                            html += `
                                <div class="insight-item ${alertClass}">
                                    <strong>${insight.message}</strong><br>
                                    <small>Action: ${insight.action}</small>
                                </div>
                            `;
                        });
                        insightsDiv.innerHTML = html;
                    } else {
                        insightsDiv.innerHTML = '<div class="insight-item">No specific insights available. Continue monitoring your business metrics.</div>';
                    }
                }
            } catch (error) {
                console.error('Error loading business insights:', error);
            }
        }
        
        // Load Predictive Insights
        async function loadPredictiveInsights() {
            try {
                const response = await fetch('/api/analytics/predictive-insights', { headers });
                if (response.ok) {
                    const data = await response.json();
                    const predictiveDiv = document.getElementById('predictiveInsights');
                    
                    if (data.insights && data.insights.length > 0) {
                        let html = '';
                        data.insights.forEach(insight => {
                            html += `
                                <div class="insight-item">
                                    <strong>${insight.title}</strong><br>
                                    ${insight.message}<br>
                                    <small>Confidence: ${(insight.confidence * 100).toFixed(0)}%</small>
                                </div>
                            `;
                        });
                        predictiveDiv.innerHTML = html;
                    } else {
                        predictiveDiv.innerHTML = '<div class="insight-item">Gathering data for predictive analysis. More insights will be available as you add more transactions.</div>';
                    }
                }
            } catch (error) {
                console.error('Error loading predictive insights:', error);
            }
        }
        
        // Load all data
        async function loadAllData() {
            await Promise.all([
                loadBusinessOverview(),
                loadKPIDashboard(),
                loadRevenueForecast(),
                loadExpenseForecast(),
                loadAdvancedCharts(),
                loadAnomalies(),
                loadBusinessInsights(),
                loadPredictiveInsights()
            ]);
        }
        
        // Initialize dashboard
        loadAllData();
        
        // Auto-refresh every 5 minutes
        setInterval(loadAllData, 300000);
    </script>
</body>
</html>
'''

def get_analytics_dashboard():
    return COMPLETE_ANALYTICS_DASHBOARD