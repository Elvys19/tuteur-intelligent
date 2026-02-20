import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';
import Card from '../components/ui/Card';
import Spinner from '../components/ui/Spinner';
import Alert from '../components/ui/Alert';
import Button from '../components/ui/Button';

export default function AdminDashboardPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [stats, setStats] = useState(null);

  useEffect(() => {
    setLoading(true);
    api
      .get('/admin/stats/')
      .then((res) => setStats(res.data || null))
      .catch((err) => setError(err.response?.data?.detail || 'Erreur de chargement du tableau de bord admin.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="py-10 text-center">
        <Spinner />
      </div>
    );
  }

  if (error) return <Alert type="error">{error}</Alert>;

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
        <Card className="border-sky-100">
          <p className="text-sm text-slate-500">Matieres</p>
          <p className="mt-1 text-2xl font-extrabold text-sky-600">Gestion</p>
          <div className="mt-3">
            <Link to="/admin/matieres">
              <Button size="sm" className="w-full">Ajouter</Button>
            </Link>
          </div>
        </Card>
        <Card className="border-emerald-100">
          <p className="text-sm text-slate-500">Cours</p>
          <p className="mt-1 text-2xl font-extrabold text-emerald-600">Gestion</p>
          <div className="mt-3">
            <Link to="/admin/cours">
              <Button size="sm" className="w-full">Ajouter</Button>
            </Link>
          </div>
        </Card>
        <Card className="border-indigo-100">
          <p className="text-sm text-slate-500">Lecons</p>
          <p className="mt-1 text-2xl font-extrabold text-indigo-600">Gestion</p>
          <div className="mt-3">
            <Link to="/admin/lecons">
              <Button size="sm" className="w-full">Ajouter</Button>
            </Link>
          </div>
        </Card>
        <Card className="border-orange-100">
          <p className="text-sm text-slate-500">Exercices</p>
          <p className="mt-1 text-2xl font-extrabold text-orange-500">Gestion</p>
          <div className="mt-3">
            <Link to="/admin/exercices">
              <Button size="sm" className="w-full">Ajouter</Button>
            </Link>
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <Card className="border-emerald-100">
          <p className="text-sm text-slate-500">Eleves</p>
          <p className="mt-1 text-3xl font-extrabold text-emerald-600">{stats?.total_students || 0}</p>
        </Card>
        <Card className="border-blue-100">
          <p className="text-sm text-slate-500">Admins</p>
          <p className="mt-1 text-3xl font-extrabold text-blue-600">{stats?.total_admins || 0}</p>
        </Card>
        <Card className="border-orange-100">
          <p className="text-sm text-slate-500">Eleves actifs (top)</p>
          <p className="mt-1 text-3xl font-extrabold text-orange-500">{(stats?.top_students || []).length}</p>
        </Card>
      </div>
    </div>
  );
}
