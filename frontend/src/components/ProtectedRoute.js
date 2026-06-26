import React from 'react';
import { Navigate } from 'react-router-dom';
import apiService from '../services/api';

const ProtectedRoute = ({ children, requiredRole }) => {
  const user = apiService.getCurrentUser();
  
  if (!apiService.isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  
  if (requiredRole && user.role !== requiredRole) {
    return <Navigate to="/login" replace />;
  }
  
  return children;
};

export default ProtectedRoute;