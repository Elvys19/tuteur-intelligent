import React, { useEffect, useState } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import api from '../services/api';
import Card from '../components/ui/Card';
import Spinner from '../components/ui/Spinner';
import EmptyState from '../components/ui/EmptyState';
import Alert from '../components/ui/Alert';
import Button from '../components/ui/Button';
import BackButton from '../components/ui/BackButton';

export default function LessonsPage() {
  const { subjectId } = useParams();
  const navigate = useNavigate();

  const [lessons, setLessons] = useState([]);
  const [selectedLessonId, setSelectedLessonId] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let mounted = true;

    setLoading(true);
    setError(null);

    api
      .get(`/lessons/?subject_id=${subjectId}`)
      .then((res) => {
        if (!mounted) return;
        const rows = res.data || [];
        setLessons(rows);
        setSelectedLessonId(rows[0]?.id ? String(rows[0].id) : '');
      })
      .catch((err) => {
        if (!mounted) return;
        const status = err.response?.status;
        if (status === 401) {
          navigate('/login', { replace: true });
          return;
        }
        setError(err.response?.data?.detail || err.message || 'Erreur lors du chargement des lecons');
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });

    return () => {
      mounted = false;
    };
  }, [subjectId, navigate]);

  const filtered = lessons || [];

  if (loading) return <div className="py-12 text-center"><Spinner /></div>;
  if (error) return <Alert>{error}</Alert>;

  return (
    <div>
      <div className="mb-6">
        <div>
          <BackButton label="Retour" />
          <h2 className="mt-2 text-3xl font-black text-slate-900 dark:text-slate-100 sm:text-4xl">3. Choisis une leçon</h2>
          <p className="mt-2 text-base text-slate-600 dark:text-slate-300">Appuie sur une leçon pour lire.</p>
        </div>
      </div>

      {filtered.length > 0 && (
        <div className="mb-6 rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <label htmlFor="lesson-select" className="mb-2 block text-sm font-semibold text-slate-700 dark:text-slate-200">
            Liste déroulante des leçons
          </label>
          <div className="flex flex-col gap-3 sm:flex-row">
            <select
              id="lesson-select"
              value={selectedLessonId}
              onChange={(e) => setSelectedLessonId(e.target.value)}
              className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-950"
            >
              {filtered.map((lesson) => (
                <option key={lesson.id} value={lesson.id}>
                  {lesson.title}
                </option>
              ))}
            </select>
            <Button
              className="w-full sm:w-auto"
              onClick={() => {
                if (!selectedLessonId) return;
                navigate(`/lesson/${selectedLessonId}`);
              }}
            >
              Ouvrir la leçon
            </Button>
          </div>
        </div>
      )}

      {filtered.length === 0 ? (
        <EmptyState title="Aucune leçon" description="Aucune leçon ne correspond à votre recherche." />
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 sm:gap-5 lg:grid-cols-3">
          {filtered.map((l) => (
            <Link key={l.id} to={`/lesson/${l.id}`}>
              <Card className="break-words p-5 transition hoverable sm:p-6">
                <div className="text-4xl" aria-hidden>📖</div>
                <div className="mt-2 text-2xl font-bold">{l.title}</div>
                <div className="mt-3">
                  <Button size="xl" className="w-full justify-center">Lire</Button>
                </div>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
