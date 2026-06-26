// API Service for Mr.CFO Frontend
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

class ApiService {
  constructor() {
    this.token = localStorage.getItem('auth_token');
  }

  getHeaders() {
    // Always get fresh token from localStorage
    this.token = localStorage.getItem('auth_token');
    
    const headers = {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    };
    
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }
    
    return headers;
  }

  async handleResponse(response) {
    const text = await response.text();
    let data;
    
    try {
      data = JSON.parse(text);
    } catch (e) {
      console.error('Failed to parse response:', text);
      throw new Error(`Server error: Invalid response (${response.status})`);
    }
    
    if (!response.ok) {
      const errorMsg = data.msg || data.message || data.error || `HTTP ${response.status}: ${response.statusText}`;
      console.error('API Error:', errorMsg, data);
      throw new Error(errorMsg);
    }
    
    return data;
  }

  async register(userData) {
    try {
      console.log('Registering user:', userData);
      const response = await fetch(`${API_BASE_URL}/api/auth/register`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify(userData),
        mode: 'cors',
      });
      const result = await this.handleResponse(response);
      console.log('Registration successful:', result);
      return result;
    } catch (error) {
      console.error('Registration error:', error);
      throw error;
    }
  }

  async login(credentials) {
    try {
      console.log('Logging in user:', credentials.email);
      const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify(credentials),
        mode: 'cors',
      });
      const data = await this.handleResponse(response);
      
      if (data.access_token) {
        this.token = data.access_token;
        localStorage.setItem('auth_token', this.token);
        localStorage.setItem('user_role', data.role);
        localStorage.setItem('user_name', data.name);
        localStorage.setItem('user_id', data.user_id);
        localStorage.setItem('user_email', data.email);
      }
      
      console.log('Login successful:', data);
      return data;
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  }

  logout() {
    this.token = null;
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user_role');
    localStorage.removeItem('user_name');
    localStorage.removeItem('user_id');
    localStorage.removeItem('user_email');
  }

  getCurrentUser() {
    return {
      token: localStorage.getItem('auth_token'),
      role: localStorage.getItem('user_role'),
      name: localStorage.getItem('user_name'),
      id: localStorage.getItem('user_id'),
      email: localStorage.getItem('user_email')
    };
  }

  isAuthenticated() {
    return !!localStorage.getItem('auth_token');
  }

  async addExpense(expenseData) {
    if (!expenseData) {
      throw new Error('Expense data is required');
    }
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/expenses/advanced`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify(expenseData),
        mode: 'cors',
      });
      return this.handleResponse(response);
    } catch (error) {
      console.error('Add expense error:', error);
      throw error;
    }
  }

  async getExpenses() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/expenses`, {
        method: 'GET',
        headers: this.getHeaders(),
        mode: 'cors',
      });
      return this.handleResponse(response);
    } catch (error) {
      console.error('Get expenses error:', error);
      throw error;
    }
  }

  async getExpenseAnalytics() {
    const response = await fetch(`${API_BASE_URL}/api/expenses/analytics`, {
      method: 'GET',
      headers: this.getHeaders(),
    });
    return this.handleResponse(response);
  }

  async addSale(saleData) {
    if (!saleData) {
      throw new Error('Sale data is required');
    }
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/sales`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify(saleData),
        mode: 'cors',
      });
      return this.handleResponse(response);
    } catch (error) {
      console.error('Add sale error:', error);
      throw error;
    }
  }

  async getSales() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/sales`, {
        method: 'GET',
        headers: this.getHeaders(),
        mode: 'cors',
      });
      return this.handleResponse(response);
    } catch (error) {
      console.error('Get sales error:', error);
      throw error;
    }
  }

  async getDashboard() {
    const response = await fetch(`${API_BASE_URL}/api/analytics/dashboard`, {
      method: 'GET',
      headers: this.getHeaders(),
    });
    return this.handleResponse(response);
  }

  async generateInvoice(invoiceData) {
    if (!invoiceData) {
      throw new Error('Invoice data is required');
    }
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/invoice/generate`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify(invoiceData),
        mode: 'cors',
      });
      return this.handleResponse(response);
    } catch (error) {
      console.error('Generate invoice error:', error);
      throw error;
    }
  }

  async getInvoices() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/invoice/list`, {
        method: 'GET',
        headers: this.getHeaders(),
        mode: 'cors',
      });
      return this.handleResponse(response);
    } catch (error) {
      console.error('Get invoices error:', error);
      throw error;
    }
  }

  async getAnomalyDetection() {
    const response = await fetch(`${API_BASE_URL}/api/ml/anomaly-detection`, {
      method: 'GET',
      headers: this.getHeaders(),
    });
    return this.handleResponse(response);
  }

  async getRevenueForecast(periods = 7) {
    const response = await fetch(`${API_BASE_URL}/api/ml/revenue-forecast?periods=${periods}`, {
      method: 'GET',
      headers: this.getHeaders(),
    });
    return this.handleResponse(response);
  }

  async getExpenseForecast(periods = 7) {
    const response = await fetch(`${API_BASE_URL}/api/ml/expense-forecast?periods=${periods}`, {
      method: 'GET',
      headers: this.getHeaders(),
    });
    return this.handleResponse(response);
  }

  async dismissAnomaly(anomalyId) {
    if (!anomalyId) {
      throw new Error('Anomaly ID is required');
    }
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/ml/anomaly-dismiss`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify({ anomaly_id: anomalyId }),
        mode: 'cors',
      });
      return this.handleResponse(response);
    } catch (error) {
      console.error('Dismiss anomaly error:', error);
      throw error;
    }
  }

  async investigateAnomaly(anomalyId) {
    if (!anomalyId) {
      throw new Error('Anomaly ID is required');
    }
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/ml/anomaly-investigate`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify({ anomaly_id: anomalyId }),
        mode: 'cors',
      });
      return this.handleResponse(response);
    } catch (error) {
      console.error('Investigate anomaly error:', error);
      throw error;
    }
  }

  async getAnomalyHistory() {
    const response = await fetch(`${API_BASE_URL}/api/ml/anomaly-history`, {
      method: 'GET',
      headers: this.getHeaders(),
    });
    return this.handleResponse(response);
  }

  async getSystemStatus() {
    const response = await fetch(`${API_BASE_URL}/api/status`, {
      method: 'GET',
      headers: this.getHeaders(),
    });
    return this.handleResponse(response);
  }

  async getProfile() {
    const response = await fetch(`${API_BASE_URL}/api/profile`, {
      method: 'GET',
      headers: this.getHeaders(),
    });
    return this.handleResponse(response);
  }

  async updateProfile(profileData) {
    const response = await fetch(`${API_BASE_URL}/api/profile/update`, {
      method: 'PUT',
      headers: this.getHeaders(),
      body: JSON.stringify(profileData),
    });
    const result = await this.handleResponse(response);
    
    // Update localStorage with new user data
    if (result.user) {
      localStorage.setItem('user_name', result.user.name);
      if (result.user.phone) {
        localStorage.setItem('user_phone', result.user.phone);
      }
    }
    
    return result;
  }
}

export default new ApiService();