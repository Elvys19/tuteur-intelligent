import React from 'react';
import { Navigate } from 'react-router-dom';
import { clearTokens, getAccess, hasValidAccess } from '../services/api';

export default function PublicOnlyRoute({ children }) {
  if (hasValidAccess()) {
    return <Navigate to="/app" replace />;
  }
  if (getAccess()) {
    clearTokens();
  }
  return children;
}
