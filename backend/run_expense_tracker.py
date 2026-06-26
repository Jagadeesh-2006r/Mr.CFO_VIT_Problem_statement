#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from advanced_expense_tracker import app

if __name__ == '__main__':
    print("Starting Advanced Expense Tracker...")
    print("Available endpoints:")
    print("- POST /api/expenses/advanced")
    print("- GET /api/expenses/analytics")
    print("- GET /api/expenses/smart-insights")
    print("- POST /api/budgets")
    print("- GET /api/expenses/overview")
    
    app.run(debug=True, host='0.0.0.0', port=5003)