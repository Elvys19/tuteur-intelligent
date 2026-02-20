import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import api, { clearTokens, getAccess } from '../services/api';

const AuthContext = createContext(null);

function toBool(value) {
  return value === true || String(value || '').toLowerCase() === 'true' || value === 1 || value === '1';
}

function normalizeRole(data) {
  return String(data?.role || '').toLowerCase() === 'admin' ? 'admin' : 'student';
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const refreshAuth = useCallback(() => {
    const token = getAccess();
    if (!token) {
      setUser(null);
      setLoading(false);
      return Promise.resolve(null);
    }

    setLoading(true);
    return api
      .get('/auth/me/')
      .then((res) => {
        const data = res.data || {};
        const profile = data.profile || {};
        const gamification = data.gamification || {};

        const role = normalizeRole(data);
        const isAdmin = !!(toBool(data?.is_admin) || toBool(data?.is_staff) || toBool(data?.is_superuser));
        const authUser = {
          id: data.id,
          username: data.username || '',
          email: data.email || '',
          role,
          roleRaw: data.role || '',
          is_admin: isAdmin,
          is_staff: toBool(data.is_staff),
          is_superuser: toBool(data.is_superuser),
          isStaff: toBool(data.is_staff),
          isSuperuser: toBool(data.is_superuser),
          fullName: profile.full_name || data.first_name || '',
          bio: profile.bio || '',
          avatar: profile.avatar || '',
          level: profile.level_name || '',
          theme: profile.theme || 'auto',
          xp: gamification.xp_total || 0,
          badges: gamification.badges || [],
          streak: gamification.streak_days || 0,
          lastActivityDate: gamification.last_activity_date,
          masteries: data.masteries || [],
          isAdmin,
        };
        setUser(authUser);
        return authUser;
      })
      .catch(() => {
        setUser(null);
        return null;
      })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    refreshAuth();
  }, [refreshAuth]);

  const logout = useCallback(() => {
    clearTokens();
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({
      user,
      loading,
      refreshAuth,
      logout,
      isAdmin: user?.isAdmin === true,
      isStudent: !!user && user?.isAdmin !== true,
    }),
    [user, loading, refreshAuth, logout]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth doit etre utilise dans AuthProvider');
  }
  return ctx;
}
