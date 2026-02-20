import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import Badge from './ui/Badge';
import Button from './ui/Button';
import { useAuth } from '../context/AuthContext';

const linkClass = ({ isActive }) =>
  `block min-h-[44px] rounded-2xl px-4 py-3 text-sm font-semibold transition ${
    isActive
      ? 'bg-emerald-500 text-white shadow-sm'
      : 'bg-white text-slate-700 hover:bg-emerald-50 border border-slate-100'
  }`;

export default function AdminLayout({ children }) {
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  return (
    <div className="space-y-4">
      <section className="rounded-3xl border border-emerald-100 bg-gradient-to-br from-emerald-50 via-cyan-50 to-orange-50 p-4 shadow-sm sm:p-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700">Espace administration</p>
            <h1 className="text-xl font-bold text-slate-900 sm:text-2xl">Panel Admin</h1>
          </div>
          <div className="flex flex-wrap items-center gap-2 sm:gap-3">
            <Badge variant="info">ADMIN</Badge>
            <Badge variant="success">{user?.username || 'Administrateur'}</Badge>
            <Button variant="ghost" size="sm" onClick={handleLogout}>
              Deconnexion
            </Button>
          </div>
        </div>
      </section>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-[260px_1fr]">
        <aside className="space-y-2 rounded-3xl border border-slate-100 bg-slate-50 p-4">
          <NavLink to="/admin" end className={linkClass}>
            Tableau de bord
          </NavLink>
          <NavLink to="/admin/courses" className={linkClass}>
            Cours
          </NavLink>
          <NavLink to="/admin/lessons" className={linkClass}>
            Lecons
          </NavLink>
          <NavLink to="/admin/matieres" className={linkClass}>
            Matieres
          </NavLink>
          <NavLink to="/admin/niveaux" className={linkClass}>
            Niveaux
          </NavLink>
          <NavLink to="/admin/exercises" className={linkClass}>
            Exercices
          </NavLink>
          <NavLink to="/admin/classes" className={linkClass}>
            Classes
          </NavLink>
          <NavLink to="/admin/users" className={linkClass}>
            Utilisateurs
          </NavLink>
          <NavLink to="/admin/analytics" className={linkClass}>
            Analytics
          </NavLink>
          <NavLink to="/admin/ai-generate" className={linkClass}>
            Generation IA
          </NavLink>
          <NavLink to="/admin/ai-exercises" className={linkClass}>
            Admin IA
          </NavLink>
        </aside>
        <div>{children}</div>
      </div>
    </div>
  );
}
