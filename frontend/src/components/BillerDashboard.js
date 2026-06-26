import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import InvoiceManager from './InvoiceManager';
import ProfileModal from './ProfileModal';
import LoadingSpinner from './LoadingSpinner';
import apiService from '../services/api';

const BillerDashboard = () => {
  const [showProfile, setShowProfile] = useState(false);
  const [theme, setTheme] = useState('light');
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const currentUser = apiService.getCurrentUser();
    if (!currentUser.token || currentUser.role !== 'biller') {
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

  return (
    <div className={`min-h-screen ${theme === 'dark' ? 'bg-gray-900' : 'bg-gradient-to-br from-blue-50 to-purple-50'}`}>
      <nav className={`${theme === 'dark' ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'} shadow-lg border-b`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                Mr.CFO Biller Dashboard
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
        {loading ? (
          <LoadingSpinner message="Loading biller dashboard..." />
        ) : (
          <InvoiceManager theme={theme} />
        )}
      </div>
      
      <ProfileModal
        isOpen={showProfile}
        onClose={() => setShowProfile(false)}
        userType="biller"
        theme={theme}
        setTheme={setTheme}
      />
    </div>
  );
};

export default BillerDashboard;