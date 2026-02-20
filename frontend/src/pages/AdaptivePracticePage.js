import React, { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import Alert from '../components/ui/Alert';
import Spinner from '../components/ui/Spinner';
import EmptyState from '../components/ui/EmptyState';

export default function AdaptivePracticePage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [started, setStarted] = useState(false);
  const [subjectId, setSubjectId] = useState(null);
  const [difficulty, setDifficulty] = useState(2);
  const [exercises, setExercises] = useState([]);
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [feedback, setFeedback] = useState('');
  const [recommendation, setRecommendation] = useState('');

  const currentExercise = useMemo(() => exercises[index] || null, [exercises, index]);

  const loadAdaptiveBatch = async (nextSubjectId = null) => {
    setLoading(true);
    setError('');
    try {
      const params = nextSubjectId ? { subject_id: nextSubjectId } : {};
      const res = await api.get('/adaptive/next-exercises/', { params });
      const payload = res.data || {};
      setExercises(payload.exercises || []);
      setIndex(0);
      setDifficulty(payload.current_difficulty || 2);
      setSubjectId(payload.subject_id || nextSubjectId || null);
      setStarted(true);
      if (!(payload.exercises || []).length) {
        setFeedback('Aucun exercice trouve pour ce niveau. Essaie une autre matiere plus tard.');
      } else {
        setFeedback('');
      }
    } catch (err) {
      if (err.response?.status === 401) {
        navigate('/login', { replace: true });
        return;
      }
      setError(err.response?.data?.detail || 'Erreur de chargement des exercices intelligents.');
    } finally {
      setLoading(false);
    }
  };

  const loadRecommendation = async () => {
    try {
      const res = await api.get('/adaptive/recommendation/');
      const data = res.data || {};
      setRecommendation(data.message || '');
      if (data.suggested_subject_id) {
        setSubjectId(data.suggested_subject_id);
      }
    } catch (err) {
      if (err.response?.status === 401) {
        navigate('/login', { replace: true });
      }
    }
  };

  const handleAnswerChange = (exerciseId, value) => {
    setAnswers((prev) => ({ ...prev, [exerciseId]: value }));
  };

  const handleSubmitCurrent = async () => {
    if (!currentExercise) return;
    setSubmitting(true);
    setError('');
    try {
      const answer = answers[currentExercise.id] || '';
      const res = await api.post('/submissions/', {
        exercise: currentExercise.id,
        answer,
      });
      if (res.data?.offline) {
        setFeedback('Reponse enregistree hors connexion. Envoi automatique a la reconnexion.');
      } else {
        setFeedback(res.data?.feedback || '');
      }

      await loadRecommendation();

      if (index + 1 < exercises.length) {
        setIndex((prev) => prev + 1);
      } else {
        await loadAdaptiveBatch(subjectId);
      }
    } catch (err) {
      if (err.response?.status === 401) {
        navigate('/login', { replace: true });
        return;
      }
      setError(err.response?.data?.detail || 'Erreur lors de la soumission.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-4">
      <Card className="border-emerald-100 bg-gradient-to-br from-emerald-50 via-cyan-50 to-yellow-50">
        <h1 className="text-2xl font-bold text-slate-900">Entrainement intelligent</h1>
        <p className="mt-1 text-sm text-slate-600">Les exercices sadaptent automatiquement a ton niveau.</p>
        <div className="mt-4">
          <Button onClick={() => loadAdaptiveBatch(subjectId)} isLoading={loading}>
            Commencer
          </Button>
        </div>
      </Card>

      {error && <Alert type="error">{error}</Alert>}
      {feedback && <Alert type="info">{feedback}</Alert>}
      {recommendation && <Alert type="success">{recommendation}</Alert>}

      {started && loading && (
        <div className="py-8 text-center">
          <Spinner />
        </div>
      )}

      {started && !loading && !currentExercise && (
        <EmptyState title="Aucun exercice disponible" description="Reessaie dans quelques instants." />
      )}

      {currentExercise && (
        <Card className="border-sky-100">
          <div className="flex items-center justify-between">
            <p className="text-sm font-semibold text-slate-600">Difficulte actuelle: {difficulty}/5</p>
            <p className="text-xs text-slate-500">
              Exercice {Math.min(index + 1, exercises.length)}/{exercises.length}
            </p>
          </div>

          <h2 className="mt-3 text-lg font-bold text-slate-900">{currentExercise.question}</h2>

          <div className="mt-4">
            {currentExercise.type === 'qcm' && Array.isArray(currentExercise.choices_json) ? (
              <div className="space-y-2">
                {currentExercise.choices_json.map((choice, idx) => (
                  <label key={`${currentExercise.id}-${idx}`} className="flex items-center gap-2 rounded-xl border border-slate-100 bg-white p-2">
                    <input
                      type="radio"
                      name={`adaptive-${currentExercise.id}`}
                      value={choice}
                      checked={answers[currentExercise.id] === choice}
                      onChange={(e) => handleAnswerChange(currentExercise.id, e.target.value)}
                    />
                    <span className="text-sm text-slate-800">{choice}</span>
                  </label>
                ))}
              </div>
            ) : (
              <Input
                label="Ta reponse"
                value={answers[currentExercise.id] || ''}
                onChange={(e) => handleAnswerChange(currentExercise.id, e.target.value)}
                placeholder="Ecris ta reponse ici"
              />
            )}
          </div>

          <div className="mt-4">
            <Button onClick={handleSubmitCurrent} isLoading={submitting}>
              Valider et continuer
            </Button>
          </div>
        </Card>
      )}
    </div>
  );
}
