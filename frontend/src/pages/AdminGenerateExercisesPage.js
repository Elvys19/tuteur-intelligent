import React, { useEffect, useMemo, useState } from 'react';
import api from '../services/api';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Alert from '../components/ui/Alert';
import Spinner from '../components/ui/Spinner';
import Select from '../components/ui/Select';
import Input from '../components/ui/Input';
import EmptyState from '../components/ui/EmptyState';

export default function AdminGenerateExercisesPage() {
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');
  const [flash, setFlash] = useState('');
  const [subjects, setSubjects] = useState([]);
  const [lessons, setLessons] = useState([]);
  const [generated, setGenerated] = useState([]);
  const [revealed, setRevealed] = useState({});
  const [form, setForm] = useState({
    subject_id: '',
    lesson_id: '',
    difficulty: 3,
    count: 5,
  });

  useEffect(() => {
    setLoading(true);
    Promise.all([api.get('/admin/subjects/'), api.get('/admin/lessons/')])
      .then(([subjectsRes, lessonsRes]) => {
        setSubjects(subjectsRes.data || []);
        setLessons(lessonsRes.data || []);
      })
      .catch((err) => setError(err.response?.data?.detail || 'Erreur de chargement des donnees.'))
      .finally(() => setLoading(false));
  }, []);

  const filteredLessons = useMemo(() => {
    if (!form.subject_id) return [];
    return lessons.filter((lesson) => String(lesson.subject) === String(form.subject_id));
  }, [lessons, form.subject_id]);

  const handleGenerate = (e) => {
    e.preventDefault();
    setGenerating(true);
    setFlash('');
    setError('');
    setGenerated([]);
    setRevealed({});

    const payload = {
      subject_id: Number(form.subject_id),
      difficulty: Math.max(1, Math.min(5, Number(form.difficulty) || 3)),
      count: Math.max(1, Math.min(10, Number(form.count) || 5)),
    };
    if (form.lesson_id) payload.lesson_id = Number(form.lesson_id);

    api
      .post('/ai/generate/', payload)
      .then((res) => {
        const created = Array.isArray(res.data) ? res.data : [];
        setGenerated(created);
        setFlash(`${created.length} exercice(s) genere(s) avec succes.`);
      })
      .catch((err) => {
        setError(err.response?.data?.detail || 'Erreur lors de la generation IA.');
      })
      .finally(() => setGenerating(false));
  };

  const toggleReveal = (id) => {
    setRevealed((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  if (loading) {
    return (
      <div className="py-10 text-center">
        <Spinner />
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {error && <Alert type="error">{error}</Alert>}
      {flash && <Alert type="success">{flash}</Alert>}

      <Card className="border-indigo-100">
        <div className="space-y-4">
          <h2 className="text-2xl font-bold text-slate-900">Generation IA des exercices</h2>
          <p className="text-sm text-slate-600">Genere des exercices selon la matiere, la lecon, la difficulte et la quantite.</p>

          <form className="grid grid-cols-1 gap-3 md:grid-cols-2" onSubmit={handleGenerate}>
            <Select
              label="Matiere"
              value={form.subject_id}
              onChange={(e) => setForm((prev) => ({ ...prev, subject_id: e.target.value, lesson_id: '' }))}
              required
            >
              <option value="">Choisir une matiere</option>
              {subjects.map((subject) => (
                <option key={subject.id} value={subject.id}>
                  {subject.name}
                </option>
              ))}
            </Select>

            <Select
              label="Lecon (optionnel)"
              value={form.lesson_id}
              onChange={(e) => setForm((prev) => ({ ...prev, lesson_id: e.target.value }))}
              disabled={!form.subject_id}
            >
              <option value="">Selection automatique</option>
              {filteredLessons.map((lesson) => (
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
              <Button type="submit" isLoading={generating}>
                Générer
              </Button>
            </div>
          </form>
        </div>
      </Card>

      <Card className="border-emerald-100">
        <h3 className="text-xl font-semibold text-slate-900">Exercices créés</h3>
        {!generated.length ? (
          <EmptyState title="Aucun exercice genere" description="Lance une generation IA pour afficher les exercices crees." />
        ) : (
          <div className="mt-4 space-y-3">
            {generated.map((exercise, idx) => (
              <div key={exercise.id || `${idx}-${exercise.question}`} className="rounded-2xl border border-slate-100 bg-white p-4">
                <p className="font-semibold text-slate-900">{exercise.question}</p>
                <p className="text-xs text-slate-500">
                  Type: {exercise.type === 'qcm' ? 'QCM' : 'Réponse courte'} | Difficulte: {exercise.difficulty}
                </p>
                <div className="mt-2">
                  <Button size="sm" variant="secondary" onClick={() => toggleReveal(exercise.id || idx)}>
                    {revealed[exercise.id || idx] ? 'Masquer la bonne reponse' : 'Afficher la bonne reponse'}
                  </Button>
                </div>
                {revealed[exercise.id || idx] && (
                  <div className="mt-2 rounded-xl border border-amber-100 bg-amber-50 p-2 text-sm text-amber-800">
                    Bonne reponse: {exercise.correct_answer}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
