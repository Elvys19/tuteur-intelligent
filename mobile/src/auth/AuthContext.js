import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import api, { clearStoredTokens, getStoredToken, setStoredTokens } from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const refreshMe = useCallback(async () => {
    try {
      const res = await api.get('/auth/me/');
      setUser(res.data || null);
      return res.data || null;
    } catch (error) {
      setUser(null);
      throw error;
    }
  }, []);

  useEffect(() => {
    let active = true;
    const bootstrap = async () => {
      try {
        const access = await getStoredToken('access_token');
        if (!access) {
          if (active) setUser(null);
          return;
        }
        const me = await api.get('/auth/me/');
        if (active) setUser(me.data || null);
      } catch (e) {
        await clearStoredTokens();
        if (active) setUser(null);
      } finally {
        if (active) setLoading(false);
      }
    };
    bootstrap();
    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (username, password) => {
    const res = await api.post('/auth/login/', { username, password });
    const access = res.data?.access;
    const refresh = res.data?.refresh;
    await setStoredTokens(access, refresh);
    const me = await api.get('/auth/me/');
    setUser(me.data || null);
    return me.data || null;
  }, []);

  const register = useCallback(async ({ username, email, password }) => {
    await api.post('/auth/register/', { username, email, password });
    return login(username, password);
  }, [login]);

  const logout = useCallback(async () => {
    await clearStoredTokens();
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({
      user,
      loading,
      isAuthenticated: !!user,
      login,
      register,
      logout,
      refreshMe,
    }),
    [user, loading, login, register, logout, refreshMe]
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
