import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import api from '../services/api';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Spinner from '../components/ui/Spinner';
import Alert from '../components/ui/Alert';
import EmptyState from '../components/ui/EmptyState';

function answersStorageKey(lessonId) {
  return `lesson_quiz_answers_${lessonId}`;
}

function getResultColor(score, total) {
  if (!total) return 'border-slate-200 bg-slate-50';
  if (score <= 3) return 'border-red-200 bg-red-50 dark:border-red-500/30 dark:bg-red-500/10';
  if (score <= 6) return 'border-orange-200 bg-orange-50 dark:border-orange-500/30 dark:bg-orange-500/10';
  return 'border-emerald-200 bg-emerald-50 dark:border-emerald-500/30 dark:bg-emerald-500/10';
}

function mentionOn10(score) {
  if (score <= 4) return 'Insuffisant';
  if (score <= 6) return 'Passable';
  if (score <= 8) return 'Bien';
  return 'Excellent';
}

function inferInteractionType(exercise) {
  const explicit = String(exercise?.interaction_type || '').trim();
  if (explicit && !(explicit === 'qcm' && exercise?.type === 'short')) return explicit;
  if (exercise?.type === 'qcm') return 'qcm';
  const question = String(exercise?.question || '').toLowerCase();
  if (/dessin|trace|dessine/.test(question)) return 'drawing';
  if (/compréhension|comprehension/.test(question)) return 'comprehension';
  if (/application/.test(question)) return 'application';
  return 'open';
}

export default function ExercisesPage() {
  const { lessonId } = useParams();
  const navigate = useNavigate();
  const canvasRef = useRef(null);
  const drawingRef = useRef(false);

  const [lessonMeta, setLessonMeta] = useState(null);
  const [exercises, setExercises] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [validationError, setValidationError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const [result, setResult] = useState(null);
  const [showCorrections, setShowCorrections] = useState(false);
  const [networkError, setNetworkError] = useState('');

  const currentExercise = exercises[currentQuestionIndex] || null;
  const totalQuestions = exercises.length;
  const currentAnswer = currentExercise ? String(answers[currentExercise.id] || '') : '';
  const currentInteractionType = useMemo(() => inferInteractionType(currentExercise), [currentExercise]);

  useEffect(() => {
    api
      .get(`/lessons/${lessonId}/`)
      .then((res) => setLessonMeta(res.data))
      .catch(() => setLessonMeta(null));
  }, [lessonId]);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(answersStorageKey(lessonId));
      if (!raw) return;
      const parsed = JSON.parse(raw);
      if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
        setAnswers(parsed);
      }
    } catch (e) {
      // ignore parse errors
    }
  }, [lessonId]);

  useEffect(() => {
    try {
      localStorage.setItem(answersStorageKey(lessonId), JSON.stringify(answers));
    } catch (e) {
      // ignore storage errors
    }
  }, [answers, lessonId]);

  useEffect(() => {
    setLoading(true);
    setError('');
    api
      .get(`/exercises/?lesson_id=${lessonId}`)
      .then((res) => {
        setExercises(Array.isArray(res.data) ? res.data.slice(0, 10) : []);
      })
      .catch((err) => {
        const status = err.response?.status;
        if (status === 401) return navigate('/login', { replace: true });
        if (status === 403) return setError("Acces refuse. Connecte-toi avec le bon compte.");
        if (status === 404) return setError("Quiz introuvable pour cette lecon.");
        setError(err.response?.data?.detail || err.message || 'Erreur lors du chargement du quiz');
      })
      .finally(() => setLoading(false));
  }, [lessonId, navigate]);

  useEffect(() => {
    if (currentInteractionType !== 'drawing') return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = '#0f766e';
    ctx.lineWidth = 3;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
  }, [currentExercise?.id, currentInteractionType]);

  const setCurrentAnswer = (value) => {
    if (!currentExercise) return;
    setAnswers((prev) => ({ ...prev, [currentExercise.id]: value }));
    setValidationError('');
  };

  const toCanvasCoordinates = (event) => {
    const canvas = canvasRef.current;
    if (!canvas) return { x: 0, y: 0 };
    const rect = canvas.getBoundingClientRect();
    return {
      x: ((event.clientX - rect.left) / rect.width) * canvas.width,
      y: ((event.clientY - rect.top) / rect.height) * canvas.height,
    };
  };

  const startDrawing = (event) => {
    if (currentInteractionType !== 'drawing') return;
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext('2d');
    if (!canvas || !ctx) return;
    const { x, y } = toCanvasCoordinates(event);
    drawingRef.current = true;
    ctx.beginPath();
    ctx.moveTo(x, y);
  };

  const draw = (event) => {
    if (!drawingRef.current || currentInteractionType !== 'drawing') return;
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext('2d');
    if (!canvas || !ctx) return;
    const { x, y } = toCanvasCoordinates(event);
    ctx.lineTo(x, y);
    ctx.stroke();
  };

  const stopDrawing = () => {
    if (!drawingRef.current || currentInteractionType !== 'drawing') return;
    drawingRef.current = false;
    const canvas = canvasRef.current;
    if (canvas) {
      setCurrentAnswer(canvas.toDataURL('image/png'));
    }
  };

  const clearCanvas = () => {
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext('2d');
    if (!canvas || !ctx) return;
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    setCurrentAnswer('');
  };

  const hasAnswer = () => String(currentAnswer).trim().length > 0;

  const handleNext = () => {
    if (!currentExercise) return;
    if (!hasAnswer()) {
      setValidationError('Essaie encore: reponds ou termine le dessin avant de continuer.');
      return;
    }
    if (currentQuestionIndex < totalQuestions - 1) {
      setCurrentQuestionIndex((prev) => prev + 1);
      return;
    }
    handleSubmitQuiz();
  };

  const handleSubmitQuiz = async () => {
    setSubmitting(true);
    setNetworkError('');
    const payload = {
      lesson_id: Number(lessonId),
      answers: exercises.map((exercise) => ({
        exercise_id: exercise.id,
        answer: String(answers[exercise.id] || '').trim(),
      })),
    };

    let attempt = 0;
    while (attempt < 3) {
      try {
        const res = await api.post('/quiz/submit/', payload);
        setResult(res.data);
        setShowCorrections(false);
        setSubmitting(false);
        return;
      } catch (err) {
        const status = err.response?.status;
        if (status === 401) {
          navigate('/login', { replace: true });
          return;
        }
        if (status === 429) {
          setNetworkError('Service occupe. Reessaie dans quelques secondes.');
          setSubmitting(false);
          return;
        }
        attempt += 1;
        if (attempt >= 3) {
          setNetworkError('Erreur reseau, reessaie.');
          setSubmitting(false);
          return;
        }
        const retryDelay = 400 * attempt;
        await new Promise((resolve) => setTimeout(resolve, retryDelay));
      }
    }
  };

  const handleRestart = () => {
    setCurrentQuestionIndex(0);
    setAnswers({});
    setValidationError('');
    setResult(null);
    setShowCorrections(false);
    setNetworkError('');
    try {
      localStorage.removeItem(answersStorageKey(lessonId));
    } catch (e) {
      // ignore storage errors
    }
  };

  if (loading) return <div className="py-12 text-center"><Spinner /></div>;
  if (error) return <Alert type="error">{error}</Alert>;
  if (!totalQuestions) return <EmptyState title="Aucun exercice" description="Cette lecon ne contient pas encore de quiz." />;

  if (result) {
    const colorClass = getResultColor(Number(result.score || 0), Number(result.total || totalQuestions));
    const total = Number(result.total || totalQuestions);
    const score = Number(result.score || 0);
    const mentionDisplay = total === 10 ? mentionOn10(score) : (result.mention || '-');
    return (
      <div className="mx-auto w-full max-w-4xl space-y-4">
        <Card className={`p-6 ${colorClass}`}>
          <h2 className="text-2xl font-bold">Bravo ! Resultat du quiz</h2>
          <p className="mt-2 text-lg font-semibold">Tu as {result.score}/{result.total}</p>
          <p className="mt-1 text-base">Score /20 : <strong>{result.score_on_20 ?? Math.round(((Number(result.score || 0) / Math.max(1, Number(result.total || totalQuestions))) * 20))}</strong></p>
          <p className="mt-1 text-base">Mention : <strong>{mentionDisplay}</strong></p>
          <p className="mt-1 text-base">{result.message || ''}</p>
          {Number(result.score_on_20 || 0) >= 10 && (
            <p className="mt-1 text-base font-semibold text-emerald-700 dark:text-emerald-300">
              Felicitations, tu as bien reussi cet entrainement.
            </p>
          )}
          <div className="mt-5 flex flex-wrap gap-2">
            <Button variant="outline" onClick={() => setShowCorrections((prev) => !prev)}>
              {showCorrections ? 'Masquer correction' : 'Voir correction'}
            </Button>
            <Button onClick={() => navigate(`/lesson/${lessonId}`)}>Revoir la lecon</Button>
            <Button variant="secondary" onClick={handleRestart}>Recommencer</Button>
          </div>
        </Card>

        {showCorrections && (
        <Card className="p-5">
          <h3 className="mb-3 text-xl font-bold">Correction simple</h3>
          {!Array.isArray(result.corrections) || !result.corrections.length ? (
            <EmptyState title="Pas de correction disponible" />
          ) : (
            <div className="space-y-3">
              {result.corrections.map((row, index) => (
                <div key={`${row.exercise_id}-${index}`} className="rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900/50">
                  <p className="font-semibold text-slate-900 dark:text-slate-100">
                    {row.is_correct ? 'Correct' : 'A corriger'} - Question {index + 1}: {row.question}
                  </p>
                  <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">Ta reponse : {row.user_answer || '(vide)'}</p>
                  <p className="text-sm text-slate-600 dark:text-slate-300">Bonne reponse : {row.correct_answer}</p>
                  <p className="mt-1 text-sm font-medium text-sky-700 dark:text-sky-300">{row.hint}</p>
                </div>
              ))}
            </div>
          )}
        </Card>
        )}

        {networkError && <Alert type="error">{networkError}</Alert>}
      </div>
    );
  }

  return (
    <div className="mx-auto w-full max-w-4xl">
      <div className="mb-4 rounded-2xl border border-slate-200 bg-white px-4 py-3 shadow-sm dark:border-slate-700 dark:bg-slate-900/80">
        <p className="text-sm font-semibold text-slate-700 dark:text-slate-200">
          Question {currentQuestionIndex + 1} / {totalQuestions} - {lessonMeta?.title || 'Quiz'}
        </p>
      </div>

      <div className="mb-4 h-2 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700">
        <div
          className="h-full rounded-full bg-emerald-500 transition-all duration-500 ease-out"
          style={{ width: `${((currentQuestionIndex + 1) / totalQuestions) * 100}%` }}
        />
      </div>

      <Card className="p-5 sm:p-6 lg:p-8">
        <p className="mb-4 text-lg font-semibold">{currentExercise.question}</p>

        {Array.isArray(currentExercise?.media_json) && currentExercise.media_json.length > 0 && (
          <div className="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-2">
            {currentExercise.media_json.map((asset, index) => (
              <div key={`exercise-media-${index}`} className="rounded-lg border border-slate-200 bg-slate-50 p-2 dark:border-slate-700 dark:bg-slate-800/60">
                {asset.inline_svg ? (
                  <div dangerouslySetInnerHTML={{ __html: String(asset.inline_svg) }} />
                ) : (
                  <img src={asset.url} alt={asset.alt || `illustration ${index + 1}`} className="h-32 w-full rounded object-cover" />
                )}
              </div>
            ))}
          </div>
        )}

        {currentInteractionType === 'qcm' && Array.isArray(currentExercise.choices_json) ? (
          <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
            {currentExercise.choices_json.map((choice, idx) => (
              <button
                key={`${currentExercise.id}-${idx}`}
                type="button"
                onClick={() => setCurrentAnswer(choice)}
                className={`flex min-h-[52px] w-full items-center gap-3 rounded-xl border px-3 py-2 text-left ${
                  currentAnswer === choice
                    ? 'border-emerald-500 bg-emerald-50 dark:bg-emerald-500/10'
                    : 'border-slate-200 dark:border-slate-700'
                }`}
              >
                <span className="inline-flex h-6 w-6 items-center justify-center rounded-full border border-slate-300 text-xs">
                  {String.fromCharCode(65 + idx)}
                </span>
                <span>{choice}</span>
              </button>
            ))}
          </div>
        ) : currentInteractionType === 'drawing' ? (
          <div className="space-y-3">
            <div className="rounded-xl border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:border-amber-500/30 dark:bg-amber-500/10 dark:text-amber-100">
              Activite de dessin: dessine dans la zone puis appuie sur "Valider mon dessin".
            </div>
            <canvas
              ref={canvasRef}
              width={720}
              height={360}
              className="w-full rounded-xl border border-slate-300 bg-white touch-none"
              onPointerDown={startDrawing}
              onPointerMove={draw}
              onPointerUp={stopDrawing}
              onPointerLeave={stopDrawing}
            />
            <div className="flex flex-wrap gap-2">
              <Button type="button" variant="secondary" onClick={clearCanvas}>Effacer</Button>
              <Button type="button" onClick={() => {
                const canvas = canvasRef.current;
                if (canvas) setCurrentAnswer(canvas.toDataURL('image/png'));
              }}
              >
                Valider mon dessin
              </Button>
            </div>
          </div>
        ) : (
          <div className="space-y-3">
            <textarea
              value={currentAnswer}
              onChange={(e) => setCurrentAnswer(e.target.value)}
              placeholder="Ecris ta reponse ici"
              className="min-h-[130px] w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-950"
            />
            <Button type="button" variant="outline" onClick={() => setCurrentAnswer(currentAnswer)}>
              Valider ma reponse
            </Button>
          </div>
        )}

        {validationError && <div className="mt-3"><Alert type="error">{validationError}</Alert></div>}
        {networkError && <div className="mt-3"><Alert type="error">{networkError}</Alert></div>}

        <div className="mt-6 grid grid-cols-1 gap-2 sm:grid-cols-2">
          <Button
            type="button"
            variant="ghost"
            className="min-h-[48px] w-full"
            disabled={currentQuestionIndex === 0}
            onClick={() => setCurrentQuestionIndex((prev) => Math.max(0, prev - 1))}
          >
            Precedent
          </Button>
          <Button onClick={handleNext} isLoading={submitting} className="min-h-[48px] w-full">
            {currentQuestionIndex === totalQuestions - 1 ? 'Soumettre mes reponses' : 'Question suivante'}
          </Button>
        </div>
      </Card>
    </div>
  );
}
