import json
import os
from datetime import datetime
from collections import defaultdict

EXPENSES_FILE = 'data/expenses.json'
BUDGETS_FILE = 'data/budgets.json'

def ensure_data_dir():
    """Ensure data directory exists"""
    os.makedirs('data', exist_ok=True)

def save_expense_locally(expense):
    """Save expense to local JSON file"""
    ensure_data_dir()
    
    expenses = []
    if os.path.exists(EXPENSES_FILE):
        with open(EXPENSES_FILE, 'r') as f:
            expenses = json.load(f)
    
    expenses.append(expense)
    
    with open(EXPENSES_FILE, 'w') as f:
        json.dump(expenses, f, indent=2, default=str)

def save_budget_locally(budget):
    """Save budget to local JSON file"""
    ensure_data_dir()
    
    budgets = []
    if os.path.exists(BUDGETS_FILE):
        with open(BUDGETS_FILE, 'r') as f:
            budgets = json.load(f)
    
    budgets.append(budget)
    
    with open(BUDGETS_FILE, 'w') as f:
        json.dump(budgets, f, indent=2, default=str)

def load_expenses_locally(user_id, period=None):
    """Load expenses from local JSON file"""
    if not os.path.exists(EXPENSES_FILE):
        return []
    
    with open(EXPENSES_FILE, 'r') as f:
        all_expenses = json.load(f)
    
    # Filter by user_id
    user_expenses = [e for e in all_expenses if e.get('user_id') == user_id]
    
    if period:
        # Apply period filter
        end_date = datetime.now()
        if period == 'month':
            start_date = end_date.replace(day=1)
        elif period == 'quarter':
            start_date = end_date - timedelta(days=90)
        elif period == 'year':
            start_date = end_date.replace(month=1, day=1)
        else:
            start_date = end_date - timedelta(days=30)
        
        filtered_expenses = []
        for expense in user_expenses:
            expense_date = datetime.strptime(expense['date'], '%Y-%m-%d')
            if start_date <= expense_date <= end_date:
                filtered_expenses.append(expense)
        
        return filtered_expenses
    
    return user_expenses

def get_category_expenses_for_month(user_id, category, month_year):
    """Get expenses for specific category and month"""
    if not os.path.exists(EXPENSES_FILE):
        return []
    
    with open(EXPENSES_FILE, 'r') as f:
        all_expenses = json.load(f)
    
    return [
        e for e in all_expenses 
        if e.get('user_id') == user_id 
        and e.get('category') == category 
        and e.get('date', '').startswith(month_year)
    ]

def get_all_user_expenses(user_id):
    """Get all expenses for a user"""
    return load_expenses_locally(user_id)

def get_monthly_trend(user_id):
    """Calculate monthly spending trend"""
    expenses = load_expenses_locally(user_id)
    
    monthly_totals = defaultdict(float)
    for expense in expenses:
        month_key = expense['date'][:7]  # YYYY-MM
        monthly_totals[month_key] += float(expense['amount'])
    
    return dict(monthly_totals)

def get_top_vendors(expenses):
    """Get top vendors by spending"""
    vendor_totals = defaultdict(float)
    for expense in expenses:
        vendor = expense.get('vendor', 'Unknown')
        if vendor:
            vendor_totals[vendor] += float(expense['amount'])
    
    return dict(sorted(vendor_totals.items(), key=lambda x: x[1], reverse=True)[:10])

def get_payment_method_distribution(expenses):
    """Get payment method distribution"""
    method_totals = defaultdict(float)
    for expense in expenses:
        method = expense.get('payment_method', 'Cash')
        method_totals[method] += float(expense['amount'])
    
    return dict(method_totals)

def get_budget_utilization(user_id):
    """Get budget utilization for user"""
    if not os.path.exists(BUDGETS_FILE):
        return {}
    
    with open(BUDGETS_FILE, 'r') as f:
        budgets = json.load(f)
    
    user_budgets = [b for b in budgets if b.get('user_id') == user_id]
    
    utilization = {}
    current_month = datetime.now().strftime('%Y-%m')
    
    for budget in user_budgets:
        category = budget['category']
        monthly_limit = float(budget['monthly_limit'])
        
        # Get current month expenses for this category
        month_expenses = get_category_expenses_for_month(user_id, category, current_month)
        total_spent = sum(float(e['amount']) for e in month_expenses)
        
        utilization[category] = {
            'spent': total_spent,
            'limit': monthly_limit,
            'percentage': (total_spent / monthly_limit * 100) if monthly_limit > 0 else 0
        }
    
    return utilization

def analyze_expense_patterns(expenses):
    """Analyze spending patterns"""
    if not expenses:
        return {}
    
    patterns = {
        'most_expensive_day': None,
        'most_expensive_category': None,
        'average_daily_spending': 0,
        'spending_frequency': {}
    }
    
    # Find most expensive day
    daily_totals = defaultdict(float)
    for expense in expenses:
        daily_totals[expense['date']] += float(expense['amount'])
    
    if daily_totals:
        most_expensive_day = max(daily_totals.items(), key=lambda x: x[1])
        patterns['most_expensive_day'] = {
            'date': most_expensive_day[0],
            'amount': most_expensive_day[1]
        }
        patterns['average_daily_spending'] = sum(daily_totals.values()) / len(daily_totals)
    
    # Find most expensive category
    category_totals = defaultdict(float)
    for expense in expenses:
        category_totals[expense['category']] += float(expense['amount'])
    
    if category_totals:
        most_expensive_category = max(category_totals.items(), key=lambda x: x[1])
        patterns['most_expensive_category'] = {
            'category': most_expensive_category[0],
            'amount': most_expensive_category[1]
        }
    
    return patterns

def get_tax_summary(expenses):
    """Calculate tax summary"""
    total_tax = sum(float(e.get('tax_amount', 0)) for e in expenses)
    taxable_expenses = [e for e in expenses if float(e.get('tax_amount', 0)) > 0]
    
    return {
        'total_tax_paid': total_tax,
        'taxable_expenses_count': len(taxable_expenses),
        'average_tax_per_expense': total_tax / len(taxable_expenses) if taxable_expenses else 0
    }

def calculate_next_occurrence(start_date, frequency):
    """Calculate next occurrence for recurring expenses"""
    from datetime import datetime, timedelta
    
    start = datetime.strptime(start_date, '%Y-%m-%d')
    
    if frequency == 'daily':
        return (start + timedelta(days=1)).strftime('%Y-%m-%d')
    elif frequency == 'weekly':
        return (start + timedelta(weeks=1)).strftime('%Y-%m-%d')
    elif frequency == 'monthly':
        if start.month == 12:
            next_date = start.replace(year=start.year + 1, month=1)
        else:
            next_date = start.replace(month=start.month + 1)
        return next_date.strftime('%Y-%m-%d')
    elif frequency == 'yearly':
        return start.replace(year=start.year + 1).strftime('%Y-%m-%d')
    
    return start_date