# HTH Business Management System

A modern frontend web application for textile business management with separate interfaces for Admin and Biller roles.

## Features

### Login & Authentication
- Separate login/sign-up for Admin and Biller
- Vibrant, elegant UI with modern colors
- "Get Started" button for quick access

### Admin Dashboard
- **Income Section**: View bills, customer purchases, and apply tax calculations
- **Expense Section**: Track shop expenses with categorization
- **Tracker Section**: Filter and analyze financial data with charts and graphs

### Tax Calculation
- Products above ₹1000: 12% tax
- Products ₹1000 or below: 5% tax
- Real-time tax calculation and bill updates

## Tech Stack
- React.js
- Tailwind CSS
- React Router DOM
- Recharts (for data visualization)

## Getting Started

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start the development server:
   ```bash
   npm start
   ```

3. Open [http://localhost:3000](http://localhost:3000) to view the application.

## Project Structure
```
src/
├── components/
│   ├── LoginPage.js          # Login/Signup interface
│   ├── AdminDashboard.js     # Main admin interface
│   ├── BillerDashboard.js    # Biller interface
│   ├── IncomeSection.js      # Income management
│   ├── ExpenseSection.js     # Expense tracking
│   ├── TrackerSection.js     # Financial analytics
│   └── BillModal.js          # Bill details modal
├── App.js                    # Main app component
├── index.js                  # Entry point
└── index.css                 # Tailwind styles
```

## Usage

1. **Login**: Choose Admin or Biller, then login or sign up
2. **Admin Dashboard**: Navigate between Income, Expenses, and Tracker sections
3. **Tax Calculation**: Click "Set Tax" on bills to apply textile tax rates
4. **Financial Tracking**: Use filters to analyze data by date, month, or year