import React from 'react';
import { Link } from 'react-router-dom';

const WelcomePage = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50 flex items-center justify-center p-4">
      <div className="max-w-4xl w-full">
        <div className="text-center mb-12">
          <h1 className="text-6xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-4">
            Mr CFO
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            Complete Business Management System for Textile Industry
          </p>
          <div className="text-4xl mb-8">🏢</div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-12">
          <div className="card text-center">
            <div className="text-4xl mb-4">👨‍💼</div>
            <h3 className="text-2xl font-bold text-gray-800 mb-4">Admin Access</h3>
            <p className="text-gray-600 mb-6">
              Full system access with analytics, expense management, and business intelligence
            </p>
            <div className="space-y-3">
              <Link to="/login" className="btn-primary w-full block">
                Admin Login
              </Link>
              <Link to="/signup" className="btn-secondary w-full block">
                Create Admin Account
              </Link>
            </div>
          </div>

          <div className="card text-center">
            <div className="text-4xl mb-4">🧾</div>
            <h3 className="text-2xl font-bold text-gray-800 mb-4">Biller Access</h3>
            <p className="text-gray-600 mb-6">
              Invoice generation, billing management, and customer transactions
            </p>
            <div className="space-y-3">
              <Link to="/login" className="btn-primary w-full block">
                Biller Login
              </Link>
              <p className="text-sm text-gray-500">
                Contact admin to create biller account
              </p>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center">
            <div className="text-3xl mb-2">📊</div>
            <h4 className="font-semibold text-gray-800">Analytics</h4>
            <p className="text-sm text-gray-600">Real-time business insights</p>
          </div>
          <div className="text-center">
            <div className="text-3xl mb-2">💰</div>
            <h4 className="font-semibold text-gray-800">Finance</h4>
            <p className="text-sm text-gray-600">Expense & income tracking</p>
          </div>
          <div className="text-center">
            <div className="text-3xl mb-2">🤖</div>
            <h4 className="font-semibold text-gray-800">AI Powered</h4>
            <p className="text-sm text-gray-600">Smart predictions & alerts</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default WelcomePage;