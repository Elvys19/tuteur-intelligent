import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api, { getAccess } from '../services/api';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Alert from '../components/ui/Alert';
import Button from '../components/ui/Button';
import EmptyState from '../components/ui/EmptyState';
import Spinner from '../components/ui/Spinner';
import BackButton from '../components/ui/BackButton';

export default function SubmitDemoPage() {
  const [exercises, setExercises] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [hintLoadingById, setHintLoadingById] = useState({});
  const [hintById, setHintById] = useState({});
  const [hintErrorById, setHintErrorById] = useState({});
  const navigate = useNavigate();

  useEffect(() => {
    if (!getAccess()) {
      navigate('/login');
      return;
    }
    setLoading(true);
    api
      .get('/exercises/?curriculum_tag=BF_DEMO_LEVEL_SUBJECT')
      .then((res) => setExercises(res.data))
      .catch((err) => setError(err.response?.data || err.message))
      .finally(() => setLoading(false));
  }, [navigate]);

  const handleChange = (id, value) => setAnswers((prev) => ({ ...prev, [id]: value }));

  const handleSubmit = (ex) => {
    setResult(null);
    setError(null);
    const payload = { exercise: ex.id, answer: answers[ex.id] || '' };
    api
      .post('/submissions/', payload)
      .then((res) => setResult(res.data))
      .catch((err) => setError(err.response?.data || err.message));
  };

  const fetchHint = (exerciseId) => {
    setHintLoadingById((prev) => ({ ...prev, [exerciseId]: true }));
    setHintErrorById((prev) => ({ ...prev, [exerciseId]: '' }));
    setHintById((prev) => ({ ...prev, [exerciseId]: '' }));

    api
      .post('/ai/hint/', {
        exercise_id: exerciseId,
        user_answer: answers[exerciseId] || '',
      })
      .then((res) => {
        setHintById((prev) => ({ ...prev, [exerciseId]: res.data?.text || 'Pas d indice disponible.' }));
      })
      .catch((err) => {
        const status = err.response?.status;
        if (status === 401) {
          navigate('/login', { replace: true });
          return;
        }
        if (status === 429) {
          setHintErrorById((prev) => ({
            ...prev,
            [exerciseId]: 'Le service IA est temporairement surchargé. Merci de réessayer dans quelques secondes.',
          }));
          return;
        }
        setHintErrorById((prev) => ({
          ...prev,
          [exerciseId]: err.response?.data?.detail || 'Erreur lors de la recuperation de l indice IA.',
        }));
      })
      .finally(() => setHintLoadingById((prev) => ({ ...prev, [exerciseId]: false })));
  };

  if (loading) return <div className="text-center py-12">Chargement des exercices de demo...</div>;
  if (error) return <Alert type="error">{typeof error === 'string' ? error : JSON.stringify(error)}</Alert>;

  if (!exercises || exercises.length === 0) {
    return (
      <div>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-2xl font-semibold">Demonstration</h2>
          <BackButton />
        </div>
        <EmptyState
          title="Aucune demonstration"
          description="Aucun exercice de demonstration trouve. Lancez `python manage.py seed_demo` sur le backend."
        />
      </div>
    );
  }

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold">Demonstration</h2>
          <div className="text-sm text-gray-600">Testez vos connaissances avec cette mini serie d exercices.</div>
        </div>
        <div>
          <BackButton />
        </div>
      </div>

      <div className="grid gap-4">
        {exercises.map((ex, idx) => (
          <Card key={ex.id} className="p-5" id={`ex-${ex.id}`}>
            <div className="flex items-start justify-between">
              <div>
                <div className="text-lg font-semibold mb-2">{ex.question}</div>
                {ex.type === 'qcm' && Array.isArray(ex.choices_json) && (
                  <div className="grid gap-2">
                    {ex.choices_json.map((c, i) => (
                      <label key={i} className="flex items-center gap-3">
                        <input
                          type="radio"
                          name={`ex-${ex.id}`}
                          value={c}
                          onChange={(e) => handleChange(ex.id, e.target.value)}
                        />
                        <span>{c}</span>
                      </label>
                    ))}
                  </div>
                )}

                {ex.type === 'short' && (
                  <div className="mt-2">
                    <Input
                      value={answers[ex.id] || ''}
                      onChange={(e) => handleChange(ex.id, e.target.value)}
                      placeholder="Votre reponse"
                    />
                  </div>
                )}
              </div>

              <div className="ml-4 flex flex-col items-end gap-2">
                <Button size="md" onClick={() => handleSubmit(ex)}>
                  Valider
                </Button>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => fetchHint(ex.id)}
                  isLoading={!!hintLoadingById[ex.id]}
                >
                  Indice IA
                </Button>
                <div className="flex gap-2">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => {
                      setAnswers((prev) => ({ ...prev, [ex.id]: '' }));
                      setResult(null);
                    }}
                  >
                    Reessayer
                  </Button>
                  <Button
                    variant="secondary"
                    size="sm"
                    onClick={() => {
                      const next = exercises[idx + 1];
                      if (next) {
                        const el = document.getElementById(`ex-${next.id}`);
                        if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
                      }
                    }}
                  >
                    Suivant
                  </Button>
                </div>
              </div>
            </div>

            {hintLoadingById[ex.id] && (
              <div className="mt-3">
                <Spinner />
              </div>
            )}

            {hintErrorById[ex.id] && (
              <div className="mt-3">
                <Alert type="error">
                  <div>{hintErrorById[ex.id]}</div>
                  {hintErrorById[ex.id].includes('temporairement surchargé') && (
                    <div className="mt-2">
                      <Button size="sm" variant="secondary" onClick={() => fetchHint(ex.id)}>
                        Réessayer
                      </Button>
                    </div>
                  )}
                </Alert>
              </div>
            )}

            {hintById[ex.id] && (
              <div className="mt-3">
                <Card className="border-blue-100 bg-blue-50">
                  <div className="text-xs font-semibold text-blue-700">Indice IA</div>
                  <div className="mt-1 whitespace-pre-line text-sm text-slate-700">{hintById[ex.id]}</div>
                </Card>
              </div>
            )}

            {result && result.exercise === ex.id && (
              <div className="mt-4">
                {result.offline ? (
                  <Alert type="success">
                    ✅ Réponse enregistrée hors connexion.
                    Elle sera envoyée automatiquement dès que la connexion revient.
                  </Alert>
                ) : (
                  <Alert type={result.is_correct ? 'success' : 'error'}>
                    <div className="font-semibold">{result.is_correct ? 'Bonne reponse' : 'Mauvaise reponse'}</div>
                    <div className="text-sm mt-1">{result.feedback}</div>
                  </Alert>
                )}
              </div>
            )}
          </Card>
        ))}
      </div>
    </div>
  );
}
