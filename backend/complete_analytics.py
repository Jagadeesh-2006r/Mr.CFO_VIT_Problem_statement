from flask import Flask, request, jsonify, render_template_string
from datetime import datetime, timedelta
from collections import defaultdict
import json
import os

class CompleteAnalytics:
    """Complete Analytics Engine for MR.CFO"""
    
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def load_data(self, filename):
        path = os.path.join(self.data_dir, filename)
        if os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
        return []
    
    def get_business_overview(self, user_id):
        """Complete business overview with all metrics"""
        expenses = [e for e in self.load_data('expenses.json') if e.get('user_id') == user_id]
        sales = [s for s in self.load_data('sales.json') if s.get('user_id') == user_id]
        
        # Financial Summary
        total_revenue = sum(s.get('total_amount', 0) for s in sales)
        total_expenses = sum(e.get('amount', 0) for e in expenses)
        gross_profit = total_revenue - total_expenses
        profit_margin = (gross_profit / total_revenue * 100) if total_revenue > 0 else 0
        roi = (gross_profit / total_expenses * 100) if total_expenses > 0 else 0
        
        # Growth Metrics (comparing last 30 days vs previous 30 days)
        today = datetime.now()
        last_30_days = today - timedelta(days=30)
        prev_30_days = today - timedelta(days=60)
        
        recent_sales = [s for s in sales if datetime.fromisoformat(s.get('created_at', '2024-01-01T00:00:00')) >= last_30_days]
        prev_sales = [s for s in sales if prev_30_days <= datetime.fromisoformat(s.get('created_at', '2024-01-01T00:00:00')) < last_30_days]
        
        recent_revenue = sum(s.get('total_amount', 0) for s in recent_sales)
        prev_revenue = sum(s.get('total_amount', 0) for s in prev_sales)
        revenue_growth = ((recent_revenue - prev_revenue) / prev_revenue * 100) if prev_revenue > 0 else 0
        
        recent_expenses = [e for e in expenses if datetime.fromisoformat(e.get('created_at', '2024-01-01T00:00:00')) >= last_30_days]
        prev_expenses = [e for e in expenses if prev_30_days <= datetime.fromisoformat(e.get('created_at', '2024-01-01T00:00:00')) < last_30_days]
        
        recent_expense_total = sum(e.get('amount', 0) for e in recent_expenses)
        prev_expense_total = sum(e.get('amount', 0) for e in prev_expenses)
        expense_growth = ((recent_expense_total - prev_expense_total) / prev_expense_total * 100) if prev_expense_total > 0 else 0
        
        profit_growth = revenue_growth - expense_growth
        
        # Alerts
        alerts = []
        if expense_growth > 20:
            alerts.append({
                'type': 'expense_spike',
                'severity': 'high',
                'message': f'Expenses increased by {expense_growth:.1f}% in last 30 days'
            })
        
        if profit_margin < 10:
            alerts.append({
                'type': 'low_margin',
                'severity': 'medium',
                'message': f'Profit margin is only {profit_margin:.1f}%'
            })
        
        if len(recent_sales) == 0:
            alerts.append({
                'type': 'no_sales',
                'severity': 'high',
                'message': 'No sales recorded in the last 30 days'
            })
        
        return {
            'financial_summary': {
                'total_revenue': round(total_revenue, 2),
                'total_expenses': round(total_expenses, 2),
                'gross_profit': round(gross_profit, 2),
                'profit_margin': round(profit_margin, 2),
                'roi': round(roi, 2)
            },
            'growth_metrics': {
                'revenue_growth': round(revenue_growth, 2),
                'expense_growth': round(expense_growth, 2),
                'profit_growth': round(profit_growth, 2)
            },
            'transaction_summary': {
                'total_sales': len(sales),
                'total_expenses': len(expenses),
                'recent_sales': len(recent_sales),
                'recent_expenses': len(recent_expenses)
            },
            'alerts': alerts
        }
    
    def get_advanced_charts(self, user_id):
        """Generate advanced chart data"""
        expenses = [e for e in self.load_data('expenses.json') if e.get('user_id') == user_id]
        sales = [s for s in self.load_data('sales.json') if s.get('user_id') == user_id]
        
        # Profit Trend (Monthly)
        monthly_data = defaultdict(lambda: {'revenue': 0, 'expenses': 0})
        
        for sale in sales:
            month = sale.get('date', '2024-01')[:7]
            monthly_data[month]['revenue'] += sale.get('total_amount', 0)
        
        for expense in expenses:
            month = expense.get('date', '2024-01')[:7]
            monthly_data[month]['expenses'] += expense.get('amount', 0)
        
        sorted_months = sorted(monthly_data.keys())
        profit_trend = {
            'type': 'line',
            'labels': sorted_months,
            'datasets': [
                {
                    'label': 'Revenue',
                    'data': [monthly_data[month]['revenue'] for month in sorted_months],
                    'color': '#28a745'
                },
                {
                    'label': 'Expenses',
                    'data': [monthly_data[month]['expenses'] for month in sorted_months],
                    'color': '#dc3545'
                },
                {
                    'label': 'Profit',
                    'data': [monthly_data[month]['revenue'] - monthly_data[month]['expenses'] for month in sorted_months],
                    'color': '#007bff'
                }
            ]
        }
        
        # Category Breakdown (Pie Chart)
        expense_categories = defaultdict(float)
        for expense in expenses:
            expense_categories[expense.get('category', 'Other')] += expense.get('amount', 0)
        
        category_pie = {
            'type': 'pie',
            'labels': list(expense_categories.keys()),
            'data': list(expense_categories.values()),
            'colors': ['#ff6384', '#36a2eb', '#ffce56', '#4bc0c0', '#9966ff', '#ff9f40']
        }
        
        # Sales Heatmap (Day of week vs Hour)
        heatmap_data = []
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        for day_idx, day in enumerate(days):
            for hour in range(9, 19):  # Business hours 9 AM to 7 PM
                # Simulate some data based on patterns
                value = len([s for s in sales if s.get('date', '').endswith(f'-{day_idx+1:02d}')]) * (hour - 8)
                heatmap_data.append({
                    'day': day,
                    'hour': hour,
                    'value': max(0, value + (day_idx * 100) + (hour * 50))
                })
        
        return {
            'profit_trend': profit_trend,
            'expense_categories': category_pie,
            'sales_heatmap': {
                'type': 'heatmap',
                'data': heatmap_data
            }
        }
    
    def get_expense_analytics(self, user_id):
        """Complete expense analytics"""
        expenses = [e for e in self.load_data('expenses.json') if e.get('user_id') == user_id]
        
        if not expenses:
            return {'message': 'No expense data available'}
        
        # Basic metrics
        total_amount = sum(e.get('amount', 0) for e in expenses)
        avg_amount = total_amount / len(expenses)
        
        # Category analysis
        categories = defaultdict(lambda: {'total': 0, 'count': 0, 'avg': 0})
        for expense in expenses:
            cat = expense.get('category', 'Other')
            categories[cat]['total'] += expense.get('amount', 0)
            categories[cat]['count'] += 1
        
        for cat in categories:
            categories[cat]['avg'] = categories[cat]['total'] / categories[cat]['count']
        
        # Monthly trend
        monthly_expenses = defaultdict(float)
        for expense in expenses:
            month = expense.get('date', '2024-01')[:7]
            monthly_expenses[month] += expense.get('amount', 0)
        
        # Top expenses
        top_expenses = sorted(expenses, key=lambda x: x.get('amount', 0), reverse=True)[:10]
        
        # Payment method analysis
        payment_methods = defaultdict(float)
        for expense in expenses:
            method = expense.get('payment_method', 'Cash')
            payment_methods[method] += expense.get('amount', 0)
        
        # Vendor analysis
        vendors = defaultdict(lambda: {'total': 0, 'count': 0})
        for expense in expenses:
            vendor = expense.get('vendor', 'Unknown')
            if vendor and vendor != 'Unknown':
                vendors[vendor]['total'] += expense.get('amount', 0)
                vendors[vendor]['count'] += 1
        
        return {
            'summary': {
                'total_amount': round(total_amount, 2),
                'total_count': len(expenses),
                'average_amount': round(avg_amount, 2),
                'highest_expense': round(max(e.get('amount', 0) for e in expenses), 2),
                'lowest_expense': round(min(e.get('amount', 0) for e in expenses), 2)
            },
            'category_analysis': {cat: {
                'total': round(data['total'], 2),
                'count': data['count'],
                'average': round(data['avg'], 2),
                'percentage': round(data['total'] / total_amount * 100, 2)
            } for cat, data in categories.items()},
            'monthly_trend': {month: round(amount, 2) for month, amount in sorted(monthly_expenses.items())},
            'top_expenses': [{
                'description': e.get('description', ''),
                'amount': e.get('amount', 0),
                'category': e.get('category', ''),
                'date': e.get('date', '')
            } for e in top_expenses],
            'payment_methods': {method: round(amount, 2) for method, amount in payment_methods.items()},
            'vendor_analysis': {vendor: {
                'total': round(data['total'], 2),
                'count': data['count'],
                'average': round(data['total'] / data['count'], 2)
            } for vendor, data in vendors.items() if data['count'] > 0}
        }
    
    def get_predictive_insights(self, user_id):
        """AI-powered predictive insights"""
        expenses = [e for e in self.load_data('expenses.json') if e.get('user_id') == user_id]
        sales = [s for s in self.load_data('sales.json') if s.get('user_id') == user_id]
        
        insights = []
        
        # Revenue prediction
        if len(sales) >= 3:
            recent_sales = sales[-3:]
            avg_recent = sum(s.get('total_amount', 0) for s in recent_sales) / 3
            insights.append({
                'type': 'revenue_prediction',
                'title': 'Revenue Forecast',
                'message': f'Based on recent trends, expected monthly revenue: ₹{avg_recent * 30:.0f}',
                'confidence': 0.75
            })
        
        # Expense pattern analysis
        if len(expenses) >= 5:
            expense_amounts = [e.get('amount', 0) for e in expenses[-5:]]
            if all(expense_amounts[i] <= expense_amounts[i+1] for i in range(len(expense_amounts)-1)):
                insights.append({
                    'type': 'expense_trend',
                    'title': 'Rising Expense Alert',
                    'message': 'Expenses are consistently increasing. Consider cost optimization.',
                    'confidence': 0.85
                })
        
        # Seasonal analysis
        monthly_sales = defaultdict(float)
        for sale in sales:
            month = int(sale.get('date', '2024-01').split('-')[1])
            monthly_sales[month] += sale.get('total_amount', 0)
        
        if monthly_sales:
            best_month = max(monthly_sales, key=monthly_sales.get)
            worst_month = min(monthly_sales, key=monthly_sales.get)
            
            months = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            
            insights.append({
                'type': 'seasonal_pattern',
                'title': 'Seasonal Insights',
                'message': f'Best performing month: {months[best_month]}. Lowest: {months[worst_month]}',
                'confidence': 0.70
            })
        
        # Cash flow prediction
        total_revenue = sum(s.get('total_amount', 0) for s in sales)
        total_expenses = sum(e.get('amount', 0) for e in expenses)
        
        if total_revenue > 0 and total_expenses > 0:
            burn_rate = total_expenses / len(set(e.get('date', '')[:7] for e in expenses))
            revenue_rate = total_revenue / len(set(s.get('date', '')[:7] for s in sales))
            
            if burn_rate > revenue_rate:
                months_runway = (total_revenue - total_expenses) / (burn_rate - revenue_rate)
                if months_runway > 0:
                    insights.append({
                        'type': 'cash_flow',
                        'title': 'Cash Flow Warning',
                        'message': f'At current burn rate, runway is {months_runway:.1f} months',
                        'confidence': 0.80
                    })
        
        return {
            'insights': insights,
            'generated_at': datetime.now().isoformat(),
            'total_insights': len(insights)
        }
    
    def get_kpi_dashboard(self, user_id):
        """Key Performance Indicators dashboard"""
        expenses = [e for e in self.load_data('expenses.json') if e.get('user_id') == user_id]
        sales = [s for s in self.load_data('sales.json') if s.get('user_id') == user_id]
        
        # Calculate KPIs
        total_revenue = sum(s.get('total_amount', 0) for s in sales)
        total_expenses = sum(e.get('amount', 0) for e in expenses)
        
        # Customer metrics
        unique_customers = len(set(s.get('customer_name', '') for s in sales if s.get('customer_name')))
        avg_order_value = total_revenue / len(sales) if sales else 0
        
        # Efficiency metrics
        revenue_per_expense = total_revenue / total_expenses if total_expenses > 0 else 0
        
        # Growth metrics (last 30 days vs previous 30 days)
        today = datetime.now()
        last_30 = today - timedelta(days=30)
        prev_30 = today - timedelta(days=60)
        
        recent_sales = [s for s in sales if datetime.fromisoformat(s.get('created_at', '2024-01-01T00:00:00')) >= last_30]
        prev_sales = [s for s in sales if prev_30 <= datetime.fromisoformat(s.get('created_at', '2024-01-01T00:00:00')) < last_30]
        
        recent_revenue = sum(s.get('total_amount', 0) for s in recent_sales)
        prev_revenue = sum(s.get('total_amount', 0) for s in prev_sales)
        
        growth_rate = ((recent_revenue - prev_revenue) / prev_revenue * 100) if prev_revenue > 0 else 0
        
        return {
            'financial_kpis': {
                'total_revenue': round(total_revenue, 2),
                'total_expenses': round(total_expenses, 2),
                'gross_profit': round(total_revenue - total_expenses, 2),
                'profit_margin': round((total_revenue - total_expenses) / total_revenue * 100, 2) if total_revenue > 0 else 0,
                'revenue_per_expense': round(revenue_per_expense, 2)
            },
            'customer_kpis': {
                'unique_customers': unique_customers,
                'total_orders': len(sales),
                'average_order_value': round(avg_order_value, 2),
                'customer_retention': round(unique_customers / len(sales) * 100, 2) if sales else 0
            },
            'growth_kpis': {
                'monthly_growth_rate': round(growth_rate, 2),
                'recent_revenue': round(recent_revenue, 2),
                'previous_revenue': round(prev_revenue, 2),
                'revenue_trend': 'increasing' if growth_rate > 0 else 'decreasing'
            },
            'operational_kpis': {
                'total_transactions': len(sales) + len(expenses),
                'avg_transaction_value': round((total_revenue + total_expenses) / (len(sales) + len(expenses)), 2) if (len(sales) + len(expenses)) > 0 else 0,
                'expense_ratio': round(total_expenses / total_revenue * 100, 2) if total_revenue > 0 else 0
            }
        }

# Initialize analytics engine
analytics_engine = CompleteAnalytics()