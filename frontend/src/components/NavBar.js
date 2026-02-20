import React, { useEffect, useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { countRequests } from '../utils/offlineQueue';
import Button from './ui/Button';
import Badge from './ui/Badge';
import Spinner from './ui/Spinner';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

export default function NavBar({ onMenuToggle }) {
  const [pendingCount, setPendingCount] = useState(0);
  const { user, loading, logout } = useAuth();
  const { isDark, toggleTheme } = useTheme();
  const navigate = useNavigate();

  useEffect(() => {
    let active = true;
    const syncQueueCount = async () => {
      try {
        const value = await countRequests();
        if (active) setPendingCount(value);
      } catch (e) {
        if (active) setPendingCount(0);
      }
    };
    syncQueueCount();
    const timer = setInterval(syncQueueCount, 3000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  return (
    <header className="sticky top-0 z-[9999] border-b border-slate-200 bg-white/90 backdrop-blur dark:border-slate-800 dark:bg-slate-950/80">
      <div className="mx-auto flex w-full max-w-7xl items-center justify-between gap-3 px-4 py-3 sm:px-6 lg:px-8">
        <div className="flex items-center gap-2 sm:gap-3">
          <button
            type="button"
            onClick={onMenuToggle}
            className="inline-flex min-h-[44px] min-w-[44px] items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-emerald-300 lg:hidden dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100 dark:hover:bg-slate-800"
            aria-label="Ouvrir le menu"
          >
            <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>
          <NavLink to={user ? '/app' : '/'} className="inline-flex min-h-[44px] items-center rounded-xl px-3 py-2 text-sm font-bold text-emerald-700 hover:bg-emerald-50 dark:text-emerald-200 dark:hover:bg-emerald-500/10">
            FunEdu
          </NavLink>
        </div>

        <div className="flex items-center gap-1.5 sm:gap-2">
          <Button
            size="sm"
            variant="ghost"
            onClick={toggleTheme}
            aria-label={isDark ? 'Activer le mode clair' : 'Activer le mode sombre'}
            className="rounded-full border border-slate-200 dark:border-slate-700"
          >
            {isDark ? 'Mode clair' : 'Mode sombre'}
          </Button>
          {loading ? (
            <Spinner />
          ) : user ? (
            <>
              {pendingCount > 0 && <Badge variant="info" className="hidden sm:inline-flex">En attente: {pendingCount}</Badge>}
              <Badge variant="success" className="max-w-[120px] truncate align-middle">{user.username}</Badge>
              <Button onClick={handleLogout} variant="ghost" size="sm">
                Deconnexion
              </Button>
            </>
          ) : (
            <div className="flex items-center gap-2">
              <NavLink to="/login" className="inline-flex min-h-[44px] items-center rounded-xl px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800/60">Connexion</NavLink>
              <NavLink to="/register" className="inline-flex min-h-[44px] items-center rounded-xl px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800/60">Inscription</NavLink>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
