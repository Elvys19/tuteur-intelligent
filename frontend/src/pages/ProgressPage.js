import React, { useEffect, useState } from 'react';
import api, { getAccess } from '../services/api';
import { Link, useNavigate } from 'react-router-dom';
import Card from '../components/ui/Card';
import Spinner from '../components/ui/Spinner';
import EmptyState from '../components/ui/EmptyState';
import Alert from '../components/ui/Alert';

export default function ProgressPage() {
  const [overview, setOverview] = useState(null);
  const [recs, setRecs] = useState([]);
  const [adaptiveMasteries, setAdaptiveMasteries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (!getAccess()) {
      navigate('/login', { replace: true });
      return;
    }

    setLoading(true);

    Promise.all([api.get('/progress/overview/'), api.get('/progress/recommendations/')])
      .then(([ov, rr]) => {
        setOverview(ov.data);
        setAdaptiveMasteries(ov.data?.adaptive_masteries || []);
        const payload = rr.data;
        if (Array.isArray(payload)) {
          setRecs(payload);
        } else {
          setRecs(payload?.recommendations || []);
        }
      })
      .catch((err) => {
        const status = err.response?.status;
        if (status === 401) return navigate('/login', { replace: true });
        setError(err.response?.data || err.message);
      })
      .finally(() => setLoading(false));
  }, [navigate]);

  if (loading) return <div className="text-center py-12"><Spinner /></div>;
  if (error) return <Alert>{JSON.stringify(error)}</Alert>;

  const adaptiveMap = new Map(
    (adaptiveMasteries || [])
      .filter((item) => !item.lesson)
      .map((item) => [Number(item.subject), item])
  );

  return (
    <div>
      <h2 className="mb-4 text-xl font-semibold sm:text-2xl">Vue de progression</h2>
      <p className="mb-4 text-sm text-slate-600 dark:text-slate-300">
        Ta difficulté s adapte automatiquement selon tes réponses.
      </p>

      <section className="mb-6">
        <div className="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4 lg:grid-cols-3">
          <Card className="p-4">
            <div className="text-sm text-slate-500 dark:text-slate-400">XP total</div>
            <div className="text-2xl font-bold">{overview?.xp || 0}</div>
          </Card>
          <Card className="p-4">
            <div className="text-sm text-slate-500 dark:text-slate-400">Meilleure serie</div>
            <div className="text-2xl font-bold">{overview?.streak_days || 0} jours</div>
          </Card>
          <Card className="p-4">
            <div className="text-sm text-slate-500 dark:text-slate-400">Progression globale</div>
            <div className="text-2xl font-bold">{overview?.overall_progress || 0}%</div>
          </Card>
        </div>

        <h3 className="text-lg font-medium mb-2">Maitrise</h3>
        {!overview?.masteries?.length && (
          <EmptyState title="Aucune donnee de maitrise" description="Completez des exercices pour construire la maitrise." />
        )}
        <div className="grid gap-3">
          {overview?.masteries?.map((m) => (
            <Card key={m.id} className="p-3">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <div className="font-medium">{m.subject_name}</div>
                  <div className="text-sm text-slate-500 dark:text-slate-400">Mis a jour le {new Date(m.updated_at).toLocaleString()}</div>
                  <div className="text-xs text-emerald-700 dark:text-emerald-300">
                    Difficulté adaptative: {adaptiveMap.get(Number(m.subject))?.difficulty_hint || 2}/5
                  </div>
                </div>
                <div className="w-full sm:w-48">
                  <div className="h-3 overflow-hidden rounded bg-slate-200 dark:bg-slate-700">
                    <div className="h-3 bg-emerald-500 dark:bg-emerald-400" style={{ width: `${m.mastery_score}%` }} />
                  </div>
                  <div className="text-sm text-right mt-1">{m.mastery_score}%</div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </section>

      <section className="mb-6">
        <h3 className="text-lg font-medium mb-2">Reussites</h3>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {(overview?.masteries || []).filter((m) => m.mastery_score >= 80).length === 0 ? (
            <EmptyState title="Aucune reussite" description="Atteignez 80% de maitrise dans une matiere pour gagner un badge." />
          ) : (
            (overview?.masteries || [])
              .filter((m) => m.mastery_score >= 80)
              .map((m) => (
                <Card key={`ach-${m.id}`} className="p-4 text-center">
                  <div className="text-lg font-semibold">{m.subject_name}</div>
                  <div className="mt-2">
                    <span className="inline-block rounded-full bg-amber-100 px-3 py-1 text-amber-800 dark:bg-amber-500/20 dark:text-amber-200">Maitrise</span>
                  </div>
                </Card>
              ))
          )}
        </div>
      </section>

      <section>
        <h3 className="text-lg font-medium mb-2">Recommandations</h3>
        {!recs.length && <EmptyState title="Aucune recommandation" />}
        <div className="grid gap-2">
          {recs.map((r) => (
            <Card key={r.id} className="p-3">
              <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                <div className="min-w-0">
                  <Link to={`/lesson/${r.lesson}`} className="block break-words font-medium text-sky-700 dark:text-sky-300">
                  {r.lesson_title}
                  </Link>
                  <div className="text-sm text-slate-500 dark:text-slate-400">{r.reason}</div>
                </div>
                <div className="shrink-0 text-sm text-slate-500 dark:text-slate-400">Priorite {r.priority}</div>
              </div>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
}
