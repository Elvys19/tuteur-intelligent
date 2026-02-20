import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Alert from '../components/ui/Alert';
import Spinner from '../components/ui/Spinner';
import EmptyState from '../components/ui/EmptyState';

export default function RevisionPage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [data, setData] = useState({ lessons: [], exercises: [], goal: { target: 5, done: 0 } });

  useEffect(() => {
    setLoading(true);
    api
      .get('/revision/today/')
      .then((res) => {
        const payload = res.data || {};
        setData({
          lessons: payload.lessons || [],
          exercises: payload.exercises || [],
          goal: payload.goal || { target: 5, done: 0 },
        });
      })
      .catch((err) => {
        const status = err.response?.status;
        if (status === 401) {
          navigate('/login', { replace: true });
          return;
        }
        setError(err.response?.data?.detail || 'Erreur de chargement de la revision.');
      })
      .finally(() => setLoading(false));
  }, [navigate]);

  if (loading) {
    return (
      <div className="py-10 text-center">
        <Spinner />
      </div>
    );
  }

  if (error) return <Alert type="error">{error}</Alert>;

  const noContent = !data.lessons.length && !data.exercises.length;

  return (
    <div className="space-y-6">
      <Card className="border-emerald-100 bg-gradient-to-br from-emerald-50 via-cyan-50 to-yellow-50">
        <h1 className="text-2xl font-bold text-slate-900">Revision du jour</h1>
        <p className="text-sm text-slate-600">Objectif du jour: {data.goal.done}/{data.goal.target} exercices.</p>
      </Card>

      {noContent ? (
        <EmptyState
          title="Aucune revision en attente"
          description="Bravo. Revenez plus tard pour vos prochaines revisions espacees."
        />
      ) : (
        <>
          <Card className="border-blue-100">
            <h2 className="text-xl font-semibold text-slate-900">Lecons recommandees</h2>
            {!data.lessons.length ? (
              <p className="mt-3 text-sm text-slate-500">Aucune lecon a revoir pour le moment.</p>
            ) : (
              <div className="mt-4 space-y-3">
                {data.lessons.map((lesson) => (
                  <div key={lesson.id} className="rounded-2xl border border-slate-100 bg-white p-4">
                    <p className="font-semibold text-slate-900">{lesson.title}</p>
                    <p className="text-xs text-slate-500">
                      {lesson.subject_name} - {lesson.level_name}
                    </p>
                    <div className="mt-2">
                      <Button size="sm" onClick={() => navigate(`/lesson/${lesson.id}`)}>
                        Revoir
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Card>

          <Card className="border-orange-100">
            <h2 className="text-xl font-semibold text-slate-900">Exercices recommandes</h2>
            {!data.exercises.length ? (
              <p className="mt-3 text-sm text-slate-500">Aucun exercice recommande aujourd hui.</p>
            ) : (
              <div className="mt-4 space-y-3">
                {data.exercises.map((exercise) => (
                  <div key={exercise.id} className="rounded-2xl border border-slate-100 bg-white p-4">
                    <p className="font-semibold text-slate-900">{exercise.question}</p>
                    <p className="text-xs text-slate-500">
                      {exercise.subject_name} - Difficulte {exercise.difficulty}
                    </p>
                    <div className="mt-2">
                      <Button size="sm" variant="secondary" onClick={() => navigate(`/exercises/${exercise.lesson_id}`)}>
                        Commencer
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Card>
        </>
      )}
    </div>
  );
}
