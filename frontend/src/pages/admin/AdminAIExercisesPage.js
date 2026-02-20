import React, { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../../services/api';
import Card from '../../components/ui/Card';
import Select from '../../components/ui/Select';
import Input from '../../components/ui/Input';
import Button from '../../components/ui/Button';
import Alert from '../../components/ui/Alert';
import Spinner from '../../components/ui/Spinner';

export default function AdminAIExercisesPage() {
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const [levels, setLevels] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [lessons, setLessons] = useState([]);
  const [generated, setGenerated] = useState([]);

  const [form, setForm] = useState({
    level_id: '',
    subject_id: '',
    lesson_id: '',
    difficulty: 3,
    count: 5,
  });

  useEffect(() => {
    let active = true;
    setLoading(true);
    api
      .get('/levels/')
      .then((res) => {
        if (!active) return;
        setLevels(Array.isArray(res.data) ? res.data : []);
      })
      .catch((err) => {
        if (!active) return;
        setError(err.response?.data?.detail || 'Erreur de chargement des niveaux.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!form.level_id) {
      setSubjects([]);
      setLessons([]);
      setForm((prev) => ({ ...prev, subject_id: '', lesson_id: '' }));
      return;
    }
    let active = true;
    api
      .get(`/subjects/?level_id=${form.level_id}`)
      .then((res) => {
        if (!active) return;
        setSubjects(Array.isArray(res.data) ? res.data : []);
        setForm((prev) => ({ ...prev, subject_id: '', lesson_id: '' }));
        setLessons([]);
      })
      .catch((err) => {
        if (!active) return;
        setError(err.response?.data?.detail || 'Erreur de chargement des matieres.');
      });
    return () => {
      active = false;
    };
  }, [form.level_id]);

  useEffect(() => {
    if (!form.subject_id) {
      setLessons([]);
      setForm((prev) => ({ ...prev, lesson_id: '' }));
      return;
    }
    let active = true;
    api
      .get(`/lessons/?subject_id=${form.subject_id}`)
      .then((res) => {
        if (!active) return;
        setLessons(Array.isArray(res.data) ? res.data : []);
        setForm((prev) => ({ ...prev, lesson_id: '' }));
      })
      .catch((err) => {
        if (!active) return;
        setError(err.response?.data?.detail || 'Erreur de chargement des lecons.');
      });
    return () => {
      active = false;
    };
  }, [form.subject_id]);

  const selectedLessonId = useMemo(() => {
    if (form.lesson_id) return Number(form.lesson_id);
    const first = generated[0];
    return first?.lesson ? Number(first.lesson) : null;
  }, [form.lesson_id, generated]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!form.subject_id) {
      setError('Veuillez choisir une matiere.');
      return;
    }

    setSubmitting(true);
    setError('');
    setSuccess('');
    setGenerated([]);

    const payload = {
      subject_id: Number(form.subject_id),
      lesson_id: form.lesson_id ? Number(form.lesson_id) : null,
      difficulty: Math.max(1, Math.min(5, Number(form.difficulty) || 3)),
      count: Math.max(1, Math.min(10, Number(form.count) || 5)),
    };

    api
      .post('/ai/generate-exercises/', payload)
      .then((res) => {
        const rows = Array.isArray(res.data) ? res.data : [];
        setGenerated(rows);
        setSuccess(`${rows.length} exercice(s) genere(s) avec succes.`);
      })
      .catch((err) => {
        const status = err.response?.status;
        if (status === 429) {
          setError('Le service IA est temporairement surchargé. Merci de réessayer dans quelques secondes.');
          return;
        }
        if (status === 409) {
          setError(err.response?.data?.detail || 'Des exercices existent déjà pour cette leçon.');
          return;
        }
        setError(err.response?.data?.detail || 'Erreur IA, réessayez');
      })
      .finally(() => setSubmitting(false));
  };

  if (loading) {
    return (
      <div className="py-12 text-center">
        <Spinner />
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {error && <Alert type="error">{error}</Alert>}
      {success && <Alert type="success">{success}</Alert>}

      <Card className="border-emerald-100">
        <h2 className="text-xl font-bold text-slate-900 sm:text-2xl">Admin IA - Generation des exercices</h2>
        <p className="mt-2 text-sm text-slate-600">Choisissez un niveau, une matiere et une lecon pour generer des exercices automatiquement.</p>

        <form className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2" onSubmit={handleSubmit}>
          <Select
            label="Niveau"
            value={form.level_id}
            onChange={(e) => setForm((prev) => ({ ...prev, level_id: e.target.value }))}
            required
          >
            <option value="">Choisir un niveau</option>
            {levels.map((level) => (
              <option key={level.id} value={level.id}>
                {level.name}
              </option>
            ))}
          </Select>

          <Select
            label="Matiere"
            value={form.subject_id}
            onChange={(e) => setForm((prev) => ({ ...prev, subject_id: e.target.value }))}
            required
            disabled={!form.level_id}
          >
            <option value="">Choisir une matiere</option>
            {subjects.map((subject) => (
              <option key={subject.id} value={subject.id}>
                {subject.name}
              </option>
            ))}
          </Select>

          <Select
            label="Lecon"
            value={form.lesson_id}
            onChange={(e) => setForm((prev) => ({ ...prev, lesson_id: e.target.value }))}
            disabled={!form.subject_id}
          >
            <option value="">Utiliser la derniere lecon</option>
            {lessons.map((lesson) => (
              <option key={lesson.id} value={lesson.id}>
                {lesson.title}
              </option>
            ))}
          </Select>

          <Input
            label="Difficulte (1-5)"
            type="number"
            min="1"
            max="5"
            value={form.difficulty}
            onChange={(e) => setForm((prev) => ({ ...prev, difficulty: e.target.value }))}
          />

          <Input
            label="Nombre (1-10)"
            type="number"
            min="1"
            max="10"
            value={form.count}
            onChange={(e) => setForm((prev) => ({ ...prev, count: e.target.value }))}
          />

          <div className="md:col-span-2">
            <Button type="submit" isLoading={submitting}>
              Generer avec l IA
            </Button>
          </div>
        </form>
      </Card>

      {!!generated.length && (
        <Card className="border-sky-100">
          <h3 className="text-lg font-semibold text-slate-900">Exercices crees</h3>
          <div className="mt-3 space-y-2">
            {generated.map((exercise) => (
              <div key={exercise.id} className="rounded-2xl border border-slate-100 bg-slate-50 p-3">
                <p className="font-semibold text-slate-900">{exercise.question}</p>
                <p className="mt-1 text-xs text-slate-600">
                  Type: {exercise.type} | Difficulte: {exercise.difficulty}
                </p>
              </div>
            ))}
          </div>

          {selectedLessonId ? (
            <div className="mt-4">
              <Link to={`/exercises/${selectedLessonId}`} className="text-sm font-semibold text-emerald-700 hover:text-emerald-800">
                Voir les exercices
              </Link>
            </div>
          ) : null}
        </Card>
      )}
    </div>
  );
}
