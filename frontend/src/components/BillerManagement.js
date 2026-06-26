import React, { useState } from 'react';

const BillerManagement = ({ theme = 'light' }) => {
  const [billers, setBillers] = useState([
    { id: 1, email: 'biller1@hth.com', name: 'John Biller', password: 'Biller@123', active: true },
    { id: 2, email: 'biller2@hth.com', name: 'Jane Biller', password: 'Biller@456', active: true }
  ]);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newBiller, setNewBiller] = useState({ name: '', email: '', password: '' });

  const generatePassword = () => {
    const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789@#$';
    let password = '';
    for (let i = 0; i < 10; i++) {
      password += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    setNewBiller({...newBiller, password});
  };

  const createBiller = (e) => {
    e.preventDefault();
    const newId = Math.max(...billers.map(b => b.id)) + 1;
    setBillers([...billers, { ...newBiller, id: newId, active: true }]);
    setNewBiller({ name: '', email: '', password: '' });
    setShowCreateForm(false);
  };

  const toggleBillerStatus = (id) => {
    setBillers(billers.map(b => b.id === id ? {...b, active: !b.active} : b));
  };

  return (
    <div className="space-y-6">
      <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl shadow-lg p-6 border border-gray-100`}>
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold">Biller Account Management</h2>
          <button
            onClick={() => setShowCreateForm(true)}
            className="btn-primary"
          >
            + Create Biller Account
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full table-auto">
            <thead>
              <tr className={`${theme === 'dark' ? 'bg-gray-700' : 'bg-gray-50'} border-b`}>
                <th className="text-left py-3 px-4 font-semibold">Name</th>
                <th className="text-left py-3 px-4 font-semibold">Email</th>
                <th className="text-left py-3 px-4 font-semibold">Password</th>
                <th className="text-left py-3 px-4 font-semibold">Status</th>
                <th className="text-left py-3 px-4 font-semibold">Actions</th>
              </tr>
            </thead>
            <tbody>
              {billers.map((biller) => (
                <tr key={biller.id} className={`border-b ${theme === 'dark' ? 'hover:bg-gray-700' : 'hover:bg-gray-50'} transition-colors`}>
                  <td className="py-3 px-4 font-medium">{biller.name}</td>
                  <td className="py-3 px-4">{biller.email}</td>
                  <td className="py-3 px-4 font-mono text-sm">{biller.password}</td>
                  <td className="py-3 px-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      biller.active 
                        ? 'bg-green-100 text-green-800' 
                        : 'bg-red-100 text-red-800'
                    }`}>
                      {biller.active ? 'Active' : 'Inactive'}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    <button
                      onClick={() => toggleBillerStatus(biller.id)}
                      className={`px-3 py-1 rounded text-sm font-medium ${
                        biller.active 
                          ? 'bg-red-100 text-red-700 hover:bg-red-200' 
                          : 'bg-green-100 text-green-700 hover:bg-green-200'
                      }`}
                    >
                      {biller.active ? 'Deactivate' : 'Activate'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {showCreateForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className={`${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white'} rounded-xl max-w-md w-full p-6`}>
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-xl font-bold">Create Biller Account</h3>
              <button
                onClick={() => setShowCreateForm(false)}
                className={`${theme === 'dark' ? 'text-gray-400 hover:text-gray-200' : 'text-gray-500 hover:text-gray-700'} text-2xl font-bold`}
              >
                ×
              </button>
            </div>

            <form onSubmit={createBiller} className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-2">Full Name</label>
                <input
                  type="text"
                  value={newBiller.name}
                  onChange={(e) => setNewBiller({...newBiller, name: e.target.value})}
                  className={`w-full px-3 py-2 border rounded-lg ${theme === 'dark' ? 'bg-gray-700 border-gray-600 text-white' : 'border-gray-300'}`}
                  required
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium mb-2">Email</label>
                <input
                  type="email"
                  value={newBiller.email}
                  onChange={(e) => setNewBiller({...newBiller, email: e.target.value})}
                  className={`w-full px-3 py-2 border rounded-lg ${theme === 'dark' ? 'bg-gray-700 border-gray-600 text-white' : 'border-gray-300'}`}
                  required
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium mb-2">Password</label>
                <div className="flex space-x-2">
                  <input
                    type="text"
                    value={newBiller.password}
                    onChange={(e) => setNewBiller({...newBiller, password: e.target.value})}
                    className={`flex-1 px-3 py-2 border rounded-lg ${theme === 'dark' ? 'bg-gray-700 border-gray-600 text-white' : 'border-gray-300'}`}
                    required
                  />
                  <button
                    type="button"
                    onClick={generatePassword}
                    className="btn-secondary"
                  >
                    Generate
                  </button>
                </div>
              </div>

              <div className="flex space-x-3 pt-4">
                <button
                  type="button"
                  onClick={() => setShowCreateForm(false)}
                  className="btn-secondary flex-1"
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary flex-1">
                  Create Account
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default BillerManagement;