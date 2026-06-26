import React, { useState, useEffect } from 'react';
import apiService from '../services/api';

const ProfileModal = ({ isOpen, onClose, userType, theme, setTheme }) => {
  const [activeTab, setActiveTab] = useState('profile');
  const [profileData, setProfileData] = useState({
    name: '',
    email: '',
    phone: '',
    role: '',
    created_at: ''
  });
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (isOpen) {
      loadProfile();
    }
  }, [isOpen]);

  const loadProfile = async () => {
    setLoading(true);
    try {
      const profile = await apiService.getProfile();
      setProfileData({
        name: profile.name || '',
        email: profile.email || '',
        phone: profile.phone || '',
        role: profile.role || '',
        created_at: profile.created_at || ''
      });
    } catch (error) {
      console.error('Failed to load profile:', error);
      // Fallback to localStorage data
      const currentUser = apiService.getCurrentUser();
      setProfileData({
        name: currentUser.name || '',
        email: currentUser.email || '',
        phone: localStorage.getItem('user_phone') || '',
        role: currentUser.role || '',
        created_at: ''
      });
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    // Validate data
    if (!profileData.name?.trim()) {
      alert('Name is required');
      return;
    }
    
    setSaving(true);
    try {
      const updateData = {
        name: profileData.name.trim(),
        phone: profileData.phone?.trim() || ''
      };
      
      await apiService.updateProfile(updateData);
      alert('Profile updated successfully!');
      onClose();
    } catch (error) {
      console.error('Failed to update profile:', error);
      alert(`Failed to update profile: ${error.message || 'Please try again'}`);
    } finally {
      setSaving(false);
    }
  };

  if (!isOpen) return null;

  const tabs = [
    { id: 'profile', label: 'Profile', icon: '👤' },
    { id: 'theme', label: 'Theme', icon: '🎨' },
    { id: 'settings', label: 'Settings', icon: '⚙️' }
  ];

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto`}>
        <div className="p-6">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-2xl font-bold">User Settings</h3>
            <button
              onClick={onClose}
              className={`${theme === 'dark' ? 'text-gray-400 hover:text-gray-200' : 'text-gray-500 hover:text-gray-700'} text-2xl font-bold`}
            >
              ×
            </button>
          </div>

          <div className="flex space-x-1 bg-gray-100 dark:bg-gray-700 rounded-lg p-1 mb-6">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex-1 flex items-center justify-center space-x-2 py-2 px-4 rounded-md font-medium transition-all ${
                  activeTab === tab.id
                    ? 'bg-white dark:bg-gray-600 text-blue-600 dark:text-blue-400 shadow-sm'
                    : 'text-gray-600 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-600'
                }`}
              >
                <span>{tab.icon}</span>
                <span>{tab.label}</span>
              </button>
            ))}
          </div>

          {activeTab === 'profile' && (
            <div className="space-y-4">
              {loading ? (
                <div className="flex justify-center items-center h-32">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                </div>
              ) : (
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className={`block text-sm font-medium mb-2 ${theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}`}>Full Name</label>
                    <input
                      type="text"
                      value={profileData.name}
                      onChange={(e) => setProfileData({...profileData, name: e.target.value})}
                      className={`w-full px-3 py-2 border rounded-lg ${theme === 'dark' ? 'bg-gray-700 border-gray-600 text-white' : 'border-gray-300'}`}
                      placeholder="Enter your full name"
                    />
                  </div>
                  <div>
                    <label className={`block text-sm font-medium mb-2 ${theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}`}>Email</label>
                    <input
                      type="email"
                      value={profileData.email}
                      readOnly
                      className={`w-full px-3 py-2 border rounded-lg bg-gray-100 ${theme === 'dark' ? 'bg-gray-600 border-gray-600 text-gray-300' : 'border-gray-300 text-gray-500'}`}
                    />
                    <p className="text-xs text-gray-500 mt-1">Email cannot be changed</p>
                  </div>
                  <div>
                    <label className={`block text-sm font-medium mb-2 ${theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}`}>Phone</label>
                    <input
                      type="tel"
                      value={profileData.phone}
                      onChange={(e) => setProfileData({...profileData, phone: e.target.value})}
                      className={`w-full px-3 py-2 border rounded-lg ${theme === 'dark' ? 'bg-gray-700 border-gray-600 text-white' : 'border-gray-300'}`}
                      placeholder="Enter your phone number"
                    />
                  </div>
                  <div>
                    <label className={`block text-sm font-medium mb-2 ${theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}`}>Role</label>
                    <input
                      type="text"
                      value={profileData.role.charAt(0).toUpperCase() + profileData.role.slice(1)}
                      readOnly
                      className={`w-full px-3 py-2 border rounded-lg bg-gray-100 ${theme === 'dark' ? 'bg-gray-600 border-gray-600 text-gray-300' : 'border-gray-300 text-gray-500'}`}
                    />
                  </div>
                  <div className="col-span-2">
                    <label className={`block text-sm font-medium mb-2 ${theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}`}>Member Since</label>
                    <input
                      type="text"
                      value={profileData.created_at ? new Date(profileData.created_at).toLocaleDateString() : 'N/A'}
                      readOnly
                      className={`w-full px-3 py-2 border rounded-lg bg-gray-100 ${theme === 'dark' ? 'bg-gray-600 border-gray-600 text-gray-300' : 'border-gray-300 text-gray-500'}`}
                    />
                  </div>
                </div>
              )}
            </div>
          )}

          {activeTab === 'theme' && (
            <div className="space-y-6">
              <div>
                <h4 className={`text-lg font-semibold mb-4 ${theme === 'dark' ? 'text-white' : 'text-gray-800'}`}>Choose Theme</h4>
                <div className="grid grid-cols-2 gap-4">
                  <button
                    onClick={() => {
                      setTheme('light');
                      localStorage.setItem('theme', 'light');
                    }}
                    className={`p-4 rounded-lg border-2 transition-all ${
                      theme === 'light' 
                        ? 'border-blue-500 bg-blue-50' 
                        : 'border-gray-300 hover:border-gray-400'
                    }`}
                  >
                    <div className="bg-white rounded p-3 mb-2">
                      <div className="h-2 bg-gray-200 rounded mb-1"></div>
                      <div className="h-2 bg-gray-100 rounded"></div>
                    </div>
                    <span className="font-medium">Light Theme</span>
                  </button>
                  <button
                    onClick={() => {
                      setTheme('dark');
                      localStorage.setItem('theme', 'dark');
                    }}
                    className={`p-4 rounded-lg border-2 transition-all ${
                      theme === 'dark' 
                        ? 'border-blue-500 bg-blue-50' 
                        : 'border-gray-300 hover:border-gray-400'
                    }`}
                  >
                    <div className="bg-gray-800 rounded p-3 mb-2">
                      <div className="h-2 bg-gray-600 rounded mb-1"></div>
                      <div className="h-2 bg-gray-700 rounded"></div>
                    </div>
                    <span className="font-medium">Dark Theme</span>
                  </button>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'settings' && (
            <div className="space-y-6">
              <div>
                <h4 className={`text-lg font-semibold mb-4 ${theme === 'dark' ? 'text-white' : 'text-gray-800'}`}>Preferences</h4>
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <span className={theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}>Email Notifications</span>
                    <input type="checkbox" defaultChecked className="toggle" />
                  </div>
                  <div className="flex items-center justify-between">
                    <span className={theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}>Auto-save Data</span>
                    <input type="checkbox" defaultChecked className="toggle" />
                  </div>
                  <div className="flex items-center justify-between">
                    <span className={theme === 'dark' ? 'text-gray-300' : 'text-gray-700'}>Show Advanced Features</span>
                    <input type="checkbox" className="toggle" />
                  </div>
                </div>
              </div>
              <div>
                <h4 className={`text-lg font-semibold mb-4 ${theme === 'dark' ? 'text-white' : 'text-gray-800'}`}>Data Management</h4>
                <div className="space-y-2">
                  <button 
                    onClick={() => alert('Export feature coming soon!')}
                    className="w-full text-left px-4 py-2 bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors"
                  >
                    Export Data
                  </button>
                  <button 
                    onClick={() => {
                      localStorage.clear();
                      alert('Cache cleared! Please login again.');
                      window.location.reload();
                    }}
                    className="w-full text-left px-4 py-2 bg-yellow-50 hover:bg-yellow-100 rounded-lg transition-colors"
                  >
                    Clear Cache
                  </button>
                  <button 
                    onClick={() => {
                      if (window.confirm('Are you sure you want to reset all settings?')) {
                        localStorage.removeItem('theme');
                        setTheme('light');
                        alert('Settings reset successfully!');
                      }
                    }}
                    className="w-full text-left px-4 py-2 bg-red-50 hover:bg-red-100 text-red-600 rounded-lg transition-colors"
                  >
                    Reset Settings
                  </button>
                </div>
              </div>
            </div>
          )}

          <div className="flex justify-end space-x-3 mt-6 pt-4 border-t">
            <button 
              onClick={onClose} 
              className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
              disabled={saving}
            >
              Cancel
            </button>
            <button 
              onClick={handleSave}
              disabled={saving || loading}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
            >
              {saving ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProfileModal;