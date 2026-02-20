import React from 'react';
import { Navigate } from 'react-router-dom';
import { clearTokens, getAccess, hasValidAccess } from '../services/api';

export default function ProtectedRoute({ children }) {
  if (!hasValidAccess()) {
    if (getAccess()) {
      clearTokens();
    }
    return <Navigate to="/login" replace />;
  }
  return children;
}
