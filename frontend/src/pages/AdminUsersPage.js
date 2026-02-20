import React, { useEffect, useState } from 'react';
import { getAdminUsers } from '../services/api';
import Card from '../components/ui/Card';
import Alert from '../components/ui/Alert';
import Spinner from '../components/ui/Spinner';
import EmptyState from '../components/ui/EmptyState';

function formatDate(value) {
  if (!value) return '-';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '-';
  return date.toLocaleString();
}

export default function AdminUsersPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [users, setUsers] = useState([]);

  useEffect(() => {
    setLoading(true);
    setError('');
    getAdminUsers()
      .then((res) => setUsers(Array.isArray(res.data) ? res.data : []))
      .catch((err) => setError(err.response?.data?.detail || 'Erreur de chargement des utilisateurs.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="py-10 text-center">
        <Spinner />
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {error ? <Alert type="error">{error}</Alert> : null}

      <Card className="border-emerald-100">
        <h2 className="text-2xl font-bold text-slate-900">Utilisateurs</h2>
        <p className="text-sm text-slate-600">Liste des comptes avec statuts d acces.</p>
      </Card>

      <Card className="border-slate-100">
        {!users.length ? (
          <EmptyState title="Aucun utilisateur" description="Aucun compte trouve." />
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-left text-slate-500">
                  <th className="px-3 py-2">Username</th>
                  <th className="px-3 py-2">Email</th>
                  <th className="px-3 py-2">Actif</th>
                  <th className="px-3 py-2">Staff</th>
                  <th className="px-3 py-2">Superuser</th>
                  <th className="px-3 py-2">Derniere connexion</th>
                </tr>
              </thead>
              <tbody>
                {users.map((user) => (
                  <tr key={user.id} className="border-b border-slate-100">
                    <td className="px-3 py-2 font-medium text-slate-800">{user.username}</td>
                    <td className="px-3 py-2 text-slate-700">{user.email || '-'}</td>
                    <td className="px-3 py-2">{user.is_active ? 'Oui' : 'Non'}</td>
                    <td className="px-3 py-2">{user.is_staff ? 'Oui' : 'Non'}</td>
                    <td className="px-3 py-2">{user.is_superuser ? 'Oui' : 'Non'}</td>
                    <td className="px-3 py-2 text-slate-600">{formatDate(user.last_login)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
