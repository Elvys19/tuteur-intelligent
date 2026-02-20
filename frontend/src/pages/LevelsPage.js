import React, { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import api from '../services/api';
import Card from '../components/ui/Card';
import EmptyState from '../components/ui/EmptyState';
import Spinner from '../components/ui/Spinner';
import Alert from '../components/ui/Alert';
import Button from '../components/ui/Button';

export default function LevelsPage() {
  const navigate = useNavigate();
  const location = useLocation();

  const [levels, setLevels] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let mounted = true;

    setLoading(true);
    setError(null);

    api
      .get('/levels/')
      .then((res) => {
        if (!mounted) return;
        setLevels(res.data || []);
      })
      .catch((err) => {
        if (!mounted) return;
        const status = err.response?.status;
        if (status === 401) {
          navigate('/login', { replace: true });
          return;
        }
        setError(err.response?.data?.detail || err.message || 'Erreur lors du chargement des niveaux');
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });

    return () => {
      mounted = false;
    };
  }, [navigate]);

  const filtered = levels || [];

  if (loading) return <div className="text-center py-12"><Spinner /></div>;
  if (error) return <Alert>{error}</Alert>;

  const byCategory = (cat) => filtered.filter((l) => l.category === cat);

  const renderSection = (catKey, title) => {
    const items = byCategory(catKey);
    if (!items.length) return null;

    const headerIcons = {
      PRIMARY: '🎒',
      MIDDLE: '📚',
      HIGH: '🎓',
    };

    return (
      <section className="mb-6 sm:mb-8" key={catKey}>
        <div className="overflow-hidden rounded-2xl p-4 sm:p-5" style={{ backgroundImage: 'none' }}>
          <div className="mb-4 flex items-start justify-between gap-3">
            <div className="flex items-start gap-3 sm:gap-4">
              <div className="text-3xl">{headerIcons[catKey]}</div>
              <div>
                <h3 className="text-2xl font-bold sm:text-3xl">{title}</h3>
                <div className="text-sm text-slate-600 dark:text-slate-300">
                  {catKey === 'PRIMARY' ? 'Cycle elementaire' : catKey === 'MIDDLE' ? 'College' : 'Lycee'}
                </div>
              </div>
            </div>
            <div className="shrink-0 text-sm text-slate-500 dark:text-slate-400">{items.length} niveaux</div>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 sm:gap-5 lg:grid-cols-3">
            {items.map((l) => {
              const badgeColors = {
                PRIMARY: 'bg-emerald-100 text-emerald-800 dark:bg-emerald-500/20 dark:text-emerald-200',
                MIDDLE: 'bg-sky-100 text-sky-800 dark:bg-sky-500/20 dark:text-sky-200',
                HIGH: 'bg-amber-100 text-amber-800 dark:bg-amber-500/20 dark:text-amber-200',
              };
              return (
                <Link key={l.id} to={`/subjects/${l.id}`}>
                  <Card className="p-0 overflow-hidden hoverable">
                    <div className={`px-4 py-3 ${badgeColors[catKey]} text-sm font-medium`}>
                      {catKey === 'PRIMARY' ? 'Primaire' : catKey === 'MIDDLE' ? 'College' : 'Lycee'}
                    </div>
                    <div className="p-5 sm:p-6">
                      <div className="text-2xl font-bold">{l.name}</div>
                      <div className="mt-3">
                        <Button size="xl" className="w-full justify-center">Choisir</Button>
                      </div>
                    </div>
                  </Card>
                </Link>
              );
            })}
          </div>
        </div>
      </section>
    );
  };

  return (
    <div>
      {location?.state?.error ? <Alert type="error">{location.state.error}</Alert> : null}
      <div className="mb-6">
        <h2 className="text-3xl font-black text-slate-900 dark:text-slate-100 sm:text-4xl">1. Choisis ta classe</h2>
        <p className="mt-2 text-base text-slate-600 dark:text-slate-300">Appuie sur ta classe pour continuer.</p>
      </div>

      {filtered.length > 0 && (
        <div>
          {renderSection('PRIMARY', 'Primaire')}
          {renderSection('MIDDLE', 'College')}
          {renderSection('HIGH', 'Lycee')}
        </div>
      )}

      {filtered.length === 0 && (
        <EmptyState title="Aucun niveau" description="Aucun niveau ne correspond a votre recherche." />
      )}
    </div>
  );
}
