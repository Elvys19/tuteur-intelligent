import React, { useEffect, useState } from 'react';
import api from '../../services/api';
import Card from '../../components/ui/Card';
import Alert from '../../components/ui/Alert';
import Spinner from '../../components/ui/Spinner';

const statCards = [
  { key: 'users_total', label: 'Utilisateurs total', color: 'text-slate-700' },
  { key: 'users_students', label: 'Eleves', color: 'text-emerald-600' },
  { key: 'users_admins', label: 'Admins', color: 'text-blue-600' },
  { key: 'lessons_total', label: 'Lecons', color: 'text-orange-500' },
  { key: 'exercises_total', label: 'Exercices', color: 'text-indigo-600' },
  { key: 'submissions_total', label: 'Soumissions total', color: 'text-purple-600' },
  { key: 'submissions_today', label: "Soumissions aujourd'hui", color: 'text-cyan-600' },
  { key: 'active_users_7d', label: 'Utilisateurs actifs (7j)', color: 'text-pink-600' },
];

export default function AdminAnalyticsPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [data, setData] = useState(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    api
      .get('/admin/analytics/')
      .then((res) => {
        if (active) setData(res.data || null);
      })
      .catch((err) => {
        if (!active) return;
        setError(err.response?.data?.detail || "Erreur de chargement des donnees d'analytics.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="py-12 text-center">
        <Spinner />
      </div>
    );
  }

  if (error) return <Alert type="error">{error}</Alert>;

  const topSubjects = data?.top_subjects_by_submissions || [];
  const mastery = data?.mastery_summary || {};

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4 xl:grid-cols-4">
        {statCards.map((item) => (
          <Card key={item.key} className="border-slate-100">
            <p className="text-sm text-slate-500">{item.label}</p>
            <p className={`mt-1 text-3xl font-extrabold ${item.color}`}>{data?.[item.key] ?? 0}</p>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-1 gap-3 sm:gap-4 lg:grid-cols-2">
        <Card className="border-indigo-100">
          <h2 className="text-lg font-bold text-slate-900">Top matieres par soumissions</h2>
          <div className="mt-3 space-y-2">
            {topSubjects.map((item) => (
              <div
                key={`${item.subject_id}-${item.subject_name}`}
                className="flex items-center justify-between gap-2 rounded-2xl border border-slate-100 bg-slate-50 px-3 py-2"
              >
                <p className="break-words font-semibold text-slate-800">{item.subject_name}</p>
                <p className="text-sm font-bold text-indigo-600">{item.count}</p>
              </div>
            ))}
            {!topSubjects.length && <p className="text-sm text-slate-500">Aucune soumission disponible.</p>}
          </div>
        </Card>

        <Card className="border-emerald-100">
          <h2 className="text-lg font-bold text-slate-900">Synthese maitrise</h2>
          <div className="mt-4 space-y-3">
            <div className="rounded-2xl border border-emerald-100 bg-emerald-50 p-3">
              <p className="text-sm text-emerald-700">Maitrise moyenne</p>
              <p className="text-2xl font-extrabold text-emerald-600">{Number(mastery.avg_mastery || 0).toFixed(2)}</p>
            </div>
            <div className="rounded-2xl border border-orange-100 bg-orange-50 p-3">
              <p className="text-sm text-orange-700">Nombre de matieres faibles (&lt; 40)</p>
              <p className="text-2xl font-extrabold text-orange-600">{mastery.low_mastery_count || 0}</p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}
