import React, { useEffect, useState } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import api from '../services/api';
import Card from '../components/ui/Card';
import EmptyState from '../components/ui/EmptyState';
import Spinner from '../components/ui/Spinner';
import Alert from '../components/ui/Alert';
import Button from '../components/ui/Button';
import BackButton from '../components/ui/BackButton';

export default function SubjectsPage() {
  const { levelId } = useParams();
  const navigate = useNavigate();

  const [subjects, setSubjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let mounted = true;

    setLoading(true);
    setError(null);

    api
      .get(`/subjects/?level_id=${levelId}`)
      .then((res) => {
        if (!mounted) return;
        setSubjects(res.data || []);
      })
      .catch((err) => {
        if (!mounted) return;
        const status = err.response?.status;
        if (status === 401) {
          navigate('/login', { replace: true });
          return;
        }
        setError(err.response?.data?.detail || err.message || 'Erreur lors du chargement des matieres');
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });

    return () => {
      mounted = false;
    };
  }, [levelId, navigate]);

  const filtered = subjects || [];

  const getIcon = (name) => {
    const n = String(name || '').toLowerCase();
    if (n.includes('math') || n.includes('arith')) return '🔢';
    if (n.includes('fran') || n.includes('gramm') || n.includes('orth')) return '📘';
    if (n.includes('histoire')) return '🏛️';
    if (n.includes('geographie') || n.includes('géographie') || n.includes('geo')) return '🗺️';
    if (n.includes('science')) return '🔬';
    if (n.includes('anglais')) return '🇬🇧';
    return '📚';
  };

  if (loading) return <div className="py-12 text-center"><Spinner /></div>;
  if (error) return <Alert>{error}</Alert>;

  return (
    <div>
      <div className="mb-6">
        <div>
          <BackButton to="/levels" label="Retour aux niveaux" />
          <h2 className="mt-2 text-3xl font-black text-slate-900 dark:text-slate-100 sm:text-4xl">2. Choisis ta matière</h2>
          <p className="mt-2 text-base text-slate-600 dark:text-slate-300">Prends une matière pour voir les leçons.</p>
        </div>
      </div>

      {filtered.length === 0 ? (
        <EmptyState title="Aucune matière" description="Aucune matière ne correspond à votre recherche." />
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 sm:gap-5 lg:grid-cols-3">
          {filtered.map((s) => (
            <Link key={s.id} to={`/lessons/${s.id}`}>
              <Card className="break-words p-5 transition hoverable sm:p-6">
                <div className="text-4xl" aria-hidden>{getIcon(s.name)}</div>
                <div className="mt-2 text-2xl font-bold">{s.name}</div>
                <div className="mt-3">
                  <Button size="xl" className="w-full justify-center">Ouvrir</Button>
                </div>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
