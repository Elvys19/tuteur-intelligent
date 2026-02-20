import React, { useEffect, useState } from 'react';
import api from '../services/api';
import Card from '../components/ui/Card';
import Alert from '../components/ui/Alert';
import Spinner from '../components/ui/Spinner';

export default function AdminStudentsStatsPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    setLoading(true);
    api
      .get('/admin/stats/')
      .then((res) => setStats(res.data))
      .catch((err) => setError(err.response?.data?.detail || err.message || 'Erreur de chargement des statistiques'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-center py-12"><Spinner /></div>;
  if (error) return <Alert type="error">{error}</Alert>;

  const mastery = stats?.mastery_distribution || {};

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card className="border-emerald-100">
          <p className="text-sm text-slate-500">Total eleves</p>
          <p className="text-3xl font-bold text-emerald-600">{stats?.total_students || 0}</p>
        </Card>
        <Card className="border-blue-100">
          <p className="text-sm text-slate-500">Total admins</p>
          <p className="text-3xl font-bold text-blue-600">{stats?.total_admins || 0}</p>
        </Card>
        <Card className="border-orange-100">
          <p className="text-sm text-slate-500">Top eleves suivis</p>
          <p className="text-3xl font-bold text-orange-500">{(stats?.top_students || []).length}</p>
        </Card>
      </div>

      <Card className="border-slate-100">
        <h2 className="text-xl font-semibold mb-3">Distribution de maitrise</h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <div className="rounded-2xl bg-red-50 border border-red-100 p-3">
            <p className="text-sm text-red-700">Faible (&lt; 40)</p>
            <p className="text-2xl font-bold text-red-600">{mastery.low || 0}</p>
          </div>
          <div className="rounded-2xl bg-amber-50 border border-amber-100 p-3">
            <p className="text-sm text-amber-700">Moyenne (40-69)</p>
            <p className="text-2xl font-bold text-amber-600">{mastery.medium || 0}</p>
          </div>
          <div className="rounded-2xl bg-emerald-50 border border-emerald-100 p-3">
            <p className="text-sm text-emerald-700">Elevee (70+)</p>
            <p className="text-2xl font-bold text-emerald-600">{mastery.high || 0}</p>
          </div>
        </div>
      </Card>

      <Card className="border-indigo-100">
        <h2 className="text-xl font-semibold mb-3">Top eleves par XP</h2>
        <div className="space-y-2">
          {(stats?.top_students || []).map((student, idx) => (
            <div key={`${student.username}-${idx}`} className="rounded-2xl border border-slate-100 p-3 flex items-center justify-between">
              <div>
                <p className="font-semibold text-slate-900">{student.username}</p>
                <p className="text-xs text-slate-500">Serie: {student.streak_days || 0} jours</p>
              </div>
              <p className="text-lg font-bold text-indigo-600">{student.xp_total || 0} XP</p>
            </div>
          ))}
          {!(stats?.top_students || []).length && <p className="text-sm text-slate-500">Aucune donnee disponible.</p>}
        </div>
      </Card>
    </div>
  );
}
