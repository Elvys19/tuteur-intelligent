import React, { useEffect } from 'react';
import { Navigate } from 'react-router-dom';
import { getAccess } from '../services/api';
import Spinner from './ui/Spinner';
import { useAuth } from '../context/AuthContext';

export default function AdminRoute({ children }) {
  const { loading, user, refreshAuth } = useAuth();

  useEffect(() => {
    if (!getAccess()) return;
    refreshAuth();
  }, [refreshAuth]);

  if (loading) {
    return (
      <div className="text-center py-12">
        <Spinner />
      </div>
    );
  }

  if (!getAccess()) {
    return <Navigate to="/login" replace />;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (user?.isAdmin === false) {
    return <Navigate to="/levels" replace state={{ error: "Vous n'etes pas administrateur" }} />;
  }

  return children;
}
