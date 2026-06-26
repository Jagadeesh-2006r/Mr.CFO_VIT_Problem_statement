import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Dashboard from './Dashboard';
import IncomeTracker from './IncomeTracker';
import SalesManager from './SalesManager';
import ExpenseManager from './ExpenseManager';
import BillerInvoiceManager from './BillerInvoiceManager';
import AnomalyDetection from './AnomalyDetection';
import Forecasting from './Forecasting';
import BillerManagement from './BillerManagement';
import SystemHealth from './SystemHealth';
import ProfileModal from './ProfileModal';
import LoadingSpinner from './LoadingSpinner';
import apiService from '../services/api';

const AdminDashboard = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [showProfile, setShowProfile] = useState(false);
  const [theme, setTheme] = useState('light');
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const currentUser = apiService.getCurrentUser();
    if (!currentUser.token || currentUser.role !== 'admin') {
      navigate('/login');
      return;
    }
    setUser(currentUser);
    setLoading(false);
  }, [navigate]);

  const handleLogout = () => {
    apiService.logout();
    navigate('/');
  };

  const tabs = [
    { id: 'dashboard', label: 'Dashboard', icon: '📊' },
    { id: 'income', label: 'Income', icon: '💰' },
    { id: 'sales', label: 'Sales', icon: '🛍️' },
    { id: 'expenses', label: 'Expenses', icon: '📋' },
    { id: 'invoices', label: 'Invoices', icon: '🧾' },
    { id: 'anomaly', label: 'AI Anomaly', icon: '🤖' },
    { id: 'forecast', label: 'Forecasting', icon: '🔮' },
    { id: 'users', label: 'Users', icon: '👥' },
    { id: 'health', label: 'System Health', icon: '🔧' }
  ];

  if (loading) {
    return <LoadingSpinner message="Loading admin dashboard..." />;
  }

  return (
    <div className={`min-h-screen ${theme === 'dark' ? 'bg-gray-900' : 'bg-gradient-to-br from-blue-50 to-purple-50'}`}>
      <nav className={`${theme === 'dark' ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'} shadow-lg border-b`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                Mr.CFO Admin Dashboard
              </h1>
              {user && (
                <span className="ml-4 text-sm text-gray-600">
                  Welcome, {user.name}
                </span>
              )}
            </div>
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setShowProfile(true)}
                className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all ${
                  theme === 'dark' 
                    ? 'bg-gray-700 text-gray-200 hover:bg-gray-600' 
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                <span className="text-lg">👤</span>
                <span>Profile</span>
              </button>
              <button onClick={handleLogout} className="btn-secondary">
                Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className={`flex space-x-1 ${theme === 'dark' ? 'bg-gray-800' : 'bg-white'} rounded-xl p-1 shadow-lg mb-8`}>
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex-1 flex items-center justify-center space-x-2 py-3 px-4 rounded-lg font-medium transition-all duration-300 ${
                activeTab === tab.id
                  ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white shadow-lg'
                  : `${theme === 'dark' ? 'text-gray-300 hover:bg-gray-700' : 'text-gray-600 hover:bg-gray-50'}`
              }`}
            >
              <span className="text-lg">{tab.icon}</span>
              <span>{tab.label}</span>
            </button>
          ))}
        </div>

        <div className="transition-all duration-300">
          {activeTab === 'dashboard' && <Dashboard theme={theme} />}
          {activeTab === 'income' && <IncomeTracker theme={theme} />}
          {activeTab === 'sales' && <SalesManager theme={theme} />}
          {activeTab === 'expenses' && <ExpenseManager theme={theme} />}
          {activeTab === 'invoices' && <BillerInvoiceManager theme={theme} />}
          {activeTab === 'anomaly' && <AnomalyDetection theme={theme} />}
          {activeTab === 'forecast' && <Forecasting theme={theme} />}
          {activeTab === 'users' && <BillerManagement theme={theme} />}
          {activeTab === 'health' && <SystemHealth theme={theme} />}
        </div>
      </div>
      
      <ProfileModal
        isOpen={showProfile}
        onClose={() => setShowProfile(false)}
        userType="admin"
        theme={theme}
        setTheme={setTheme}
      />
    </div>
  );
};

export default AdminDashboard;