import React, { useEffect, useMemo, useState } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import NavBar from './NavBar';
import OfflineBanner from './OfflineBanner';
import { useAuth } from '../context/AuthContext';

function sidebarLinkClass(isActive) {
  return `block min-h-[44px] rounded-xl px-3 py-2 text-sm font-medium transition ${
    isActive
      ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-500/10 dark:text-emerald-200'
      : 'text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800/60'
  }`;
}

export default function Layout({ children }) {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const location = useLocation();
  const { user } = useAuth();

  useEffect(() => {
    setDrawerOpen(false);
  }, [location.pathname]);

  const links = useMemo(() => {
    if (!user) return [{ to: '/', label: 'Accueil' }];
    const base = [
      { to: '/app', label: 'Accueil' },
      { to: '/levels', label: 'Niveaux' },
      { to: '/chat', label: 'Chat IA' },
      { to: '/progress', label: 'Progression' },
      { to: '/profile', label: 'Profil' },
    ];
    if (user?.is_admin === true) base.push({ to: '/admin', label: 'Administration' });
    return base;
  }, [user]);

  return (
    <div className="min-h-screen overflow-x-hidden bg-slate-50 text-slate-900 transition-colors duration-300 dark:bg-slate-950 dark:text-slate-100">
      <NavBar onMenuToggle={() => setDrawerOpen((prev) => !prev)} />
      <OfflineBanner />

      <aside className="fixed inset-y-0 left-0 z-40 hidden w-72 border-r border-slate-200 bg-white/95 px-4 pb-4 pt-24 lg:block dark:border-slate-800 dark:bg-slate-950/95">
        <nav className="space-y-2">
          {links.map((link) => (
            <NavLink key={link.to} to={link.to} className={({ isActive }) => sidebarLinkClass(isActive)}>
              {link.label}
            </NavLink>
          ))}
        </nav>
      </aside>

      {drawerOpen && (
        <>
          <button
            type="button"
            aria-label="Fermer le menu"
            className="fixed inset-0 z-40 bg-slate-900/35 lg:hidden"
            onClick={() => setDrawerOpen(false)}
          />
          <aside className="fixed inset-y-0 left-0 z-50 w-72 border-r border-slate-200 bg-white p-4 pt-20 shadow-xl lg:hidden dark:border-slate-800 dark:bg-slate-950">
            <nav className="space-y-2">
              {links.map((link) => (
                <NavLink key={link.to} to={link.to} className={({ isActive }) => sidebarLinkClass(isActive)}>
                  {link.label}
                </NavLink>
              ))}
            </nav>
          </aside>
        </>
      )}

      <main className="w-full px-4 py-6 sm:px-6 lg:pl-[19rem] lg:pr-8">
        <div className="mx-auto w-full max-w-7xl">{children}</div>
      </main>

      <footer className="border-t border-slate-200 p-4 text-center text-sm text-slate-500 lg:pl-[19rem] dark:border-slate-800 dark:text-slate-400">
        (c) Tuteur Demo - Prototype
      </footer>
    </div>
  );
}
