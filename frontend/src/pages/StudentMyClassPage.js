import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import Card from '../components/ui/Card';
import Alert from '../components/ui/Alert';
import Spinner from '../components/ui/Spinner';
import EmptyState from '../components/ui/EmptyState';

export default function StudentMyClassPage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [classes, setClasses] = useState([]);

  useEffect(() => {
    setLoading(true);
    setError('');
    api
      .get('/me/classes/')
      .then((res) => setClasses(res.data?.classes || []))
      .catch((err) => {
        if (err.response?.status === 401) {
          navigate('/login', { replace: true });
          return;
        }
        setError(err.response?.data?.detail || 'Erreur de chargement de ma classe.');
      })
      .finally(() => setLoading(false));
  }, [navigate]);

  if (loading) {
    return (
      <div className="py-12 text-center">
        <Spinner />
      </div>
    );
  }

  if (error) return <Alert type="error">{error}</Alert>;

  if (!classes.length) {
    return (
      <EmptyState
        title="Aucune classe assignee"
        description="Ton administrateur na pas encore cree ou assigne de classe."
      />
    );
  }

  return (
    <div className="space-y-4">
      <Card className="border-emerald-100">
        <h1 className="text-2xl font-bold text-slate-900">Ma classe</h1>
        <p className="text-sm text-slate-600">Retrouve tes classes et les affectations a suivre.</p>
      </Card>

      {classes.map((classGroup) => (
        <Card key={classGroup.id} className="border-sky-100">
          <h2 className="text-xl font-semibold text-slate-900">{classGroup.name}</h2>
          <p className="text-xs text-slate-500">Niveau: {classGroup.level_name}</p>

          <div className="mt-3 space-y-2">
            {(classGroup.assignments || []).map((assignment) => (
              <div key={assignment.id} className="rounded-2xl border border-slate-100 bg-white p-3">
                <p className="font-semibold text-slate-900">{assignment.lesson_title || assignment.subject_name || 'Affectation'}</p>
                <p className="text-xs text-slate-500">
                  Matiere: {assignment.subject_name || 'Non definie'} | Lecon: {assignment.lesson_title || 'Non definie'}
                </p>
                {assignment.notes ? <p className="mt-1 text-sm text-slate-700">{assignment.notes}</p> : null}
              </div>
            ))}
            {!(classGroup.assignments || []).length && (
              <p className="text-sm text-slate-500">Aucune affectation pour cette classe.</p>
            )}
          </div>
        </Card>
      ))}
    </div>
  );
}
