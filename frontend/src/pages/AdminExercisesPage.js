import React, { useEffect, useMemo, useState } from 'react';
import api from '../services/api';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import Alert from '../components/ui/Alert';
import Spinner from '../components/ui/Spinner';
import EmptyState from '../components/ui/EmptyState';
import Select from '../components/ui/Select';
import Modal from '../components/ui/Modal';

const INITIAL_FORM = {
  id: null,
  lesson: '',
  type: 'qcm',
  question: '',
  choices: ['', ''],
  correct_answer: '',
  difficulty: 1,
  curriculum_tag: '',
};

export default function AdminExercisesPage() {
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [flash, setFlash] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [lessons, setLessons] = useState([]);
  const [exercises, setExercises] = useState([]);
  const [lessonFilter, setLessonFilter] = useState('');
  const [form, setForm] = useState(INITIAL_FORM);

  const lessonLabelById = useMemo(() => {
    const map = new Map();
    lessons.forEach((lesson) => map.set(lesson.id, lesson.title));
    return map;
  }, [lessons]);

  const filteredExercises = useMemo(() => {
    if (!lessonFilter) return exercises;
    return exercises.filter((exercise) => String(exercise.lesson) === String(lessonFilter));
  }, [exercises, lessonFilter]);

  const loadData = () => {
    setLoading(true);
    setError('');
    Promise.all([api.get('/admin/lessons/'), api.get('/admin/exercises/')])
      .then(([lessonsRes, exercisesRes]) => {
        setLessons(lessonsRes.data || []);
        setExercises(exercisesRes.data || []);
      })
      .catch((err) => setError(err.response?.data?.detail || 'Erreur de chargement des exercices.'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadData();
  }, []);

  const resetForm = () => {
    setForm(INITIAL_FORM);
    setIsModalOpen(false);
  };

  const openCreate = () => {
    setForm(INITIAL_FORM);
    setFlash(null);
    setIsModalOpen(true);
  };

  const openEdit = (exercise) => {
    setForm({
      id: exercise.id,
      lesson: String(exercise.lesson || ''),
      type: exercise.type || 'qcm',
      question: exercise.question || '',
      choices:
        exercise.type === 'qcm' && Array.isArray(exercise.choices_json) && exercise.choices_json.length
          ? exercise.choices_json
          : ['', ''],
      correct_answer: exercise.correct_answer || '',
      difficulty: Number(exercise.difficulty || 1),
      curriculum_tag: exercise.curriculum_tag || '',
    });
    setFlash(null);
    setIsModalOpen(true);
  };

  const updateChoice = (index, value) => {
    setForm((prev) => ({
      ...prev,
      choices: prev.choices.map((choice, i) => (i === index ? value : choice)),
    }));
  };

  const addChoice = () => {
    setForm((prev) => ({ ...prev, choices: [...prev.choices, ''] }));
  };

  const removeChoice = (index) => {
    setForm((prev) => {
      const next = prev.choices.filter((_, i) => i !== index);
      return { ...prev, choices: next.length ? next : [''] };
    });
  };

  const submitExercise = (e) => {
    e.preventDefault();
    setSaving(true);
    setFlash(null);

    const cleanedChoices = form.choices.map((choice) => choice.trim()).filter(Boolean);

    const payload = {
      lesson: Number(form.lesson),
      type: form.type,
      question: form.question.trim(),
      choices_json: form.type === 'qcm' ? cleanedChoices : null,
      correct_answer: form.correct_answer.trim(),
      difficulty: Math.max(1, Math.min(5, Number(form.difficulty) || 1)),
      curriculum_tag: form.curriculum_tag.trim() || null,
    };

    const request = form.id
      ? api.patch(`/admin/exercises/${form.id}/`, payload)
      : api.post('/admin/exercises/', payload);

    request
      .then(() => {
        setFlash({
          type: 'success',
          text: form.id ? 'Exercice modifie avec succes.' : 'Exercice cree avec succes.',
        });
        resetForm();
        loadData();
      })
      .catch((err) => {
        setFlash({
          type: 'error',
          text: err.response?.data?.detail || 'Erreur lors de la sauvegarde de l exercice.',
        });
      })
      .finally(() => setSaving(false));
  };

  const deleteExercise = (exercise) => {
    if (!window.confirm('Confirmer la suppression de cet exercice ?')) return;
    api
      .delete(`/admin/exercises/${exercise.id}/`)
      .then(() => {
        setFlash({ type: 'success', text: 'Exercice supprime avec succes.' });
        loadData();
      })
      .catch((err) => {
        setFlash({
          type: 'error',
          text: err.response?.data?.detail || 'Erreur lors de la suppression de l exercice.',
        });
      });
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
      {flash && <Alert type={flash.type}>{flash.text}</Alert>}

      <Card className="border-blue-100">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Gestion des exercices</h2>
            <p className="text-sm text-slate-600">Section Entrainement: les exercices sont geres separement.</p>
          </div>
          <Button onClick={openCreate}>Ajouter un exercice</Button>
        </div>
      </Card>

      <Card className="border-emerald-100">
        <div className="space-y-4">
          <Select label="Filtrer par lecon" value={lessonFilter} onChange={(e) => setLessonFilter(e.target.value)}>
            <option value="">Toutes les lecons</option>
            {lessons.map((lesson) => (
              <option key={lesson.id} value={lesson.id}>
                {lesson.title}
              </option>
            ))}
          </Select>

          {!filteredExercises.length ? (
            <EmptyState
              title="Aucun exercice disponible"
              description="Ajoute un exercice QCM ou reponse courte pour demarrer l entrainement."
            />
          ) : (
            <div className="space-y-3">
              {filteredExercises.map((exercise) => (
                <div key={exercise.id} className="rounded-2xl border border-slate-100 bg-white p-4 shadow-sm">
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                    <div>
                      <p className="font-semibold text-slate-900">{exercise.question}</p>
                      <p className="text-xs text-slate-500">
                        {lessonLabelById.get(exercise.lesson) || `Lecon #${exercise.lesson}`} |{' '}
                        {exercise.type === 'qcm' ? 'QCM' : 'Reponse courte'} | Difficulte {exercise.difficulty}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <Button variant="secondary" size="sm" onClick={() => openEdit(exercise)}>
                        Modifier
                      </Button>
                      <Button variant="danger" size="sm" onClick={() => deleteExercise(exercise)}>
                        Supprimer
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </Card>

      <Modal
        isOpen={isModalOpen}
        title={form.id ? 'Modifier un exercice' : 'Ajouter un exercice'}
        onClose={resetForm}
      >
        <form className="space-y-4" onSubmit={submitExercise}>
          <Select
            label="Lecon"
            value={form.lesson}
            onChange={(e) => setForm((prev) => ({ ...prev, lesson: e.target.value }))}
            required
          >
            <option value="">Choisir une lecon</option>
            {lessons.map((lesson) => (
              <option key={lesson.id} value={lesson.id}>
                {lesson.title}
              </option>
            ))}
          </Select>

          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <Select
              label="Type"
              value={form.type}
              onChange={(e) => setForm((prev) => ({ ...prev, type: e.target.value }))}
            >
              <option value="qcm">QCM</option>
              <option value="short">Reponse courte</option>
            </Select>
            <Input
              label="Difficulte (1 a 5)"
              type="number"
              min="1"
              max="5"
              value={form.difficulty}
              onChange={(e) => setForm((prev) => ({ ...prev, difficulty: e.target.value }))}
            />
          </div>

          <Input
            label="Question"
            value={form.question}
            onChange={(e) => setForm((prev) => ({ ...prev, question: e.target.value }))}
            required
          />

          {form.type === 'qcm' && (
            <div className="space-y-2 rounded-2xl border border-slate-100 bg-slate-50 p-3">
              <div className="flex items-center justify-between">
                <p className="text-sm font-semibold text-slate-700">Choix du QCM</p>
                <Button type="button" size="sm" variant="secondary" onClick={addChoice}>
                  Ajouter un choix
                </Button>
              </div>
              {form.choices.map((choice, index) => (
                <div key={`${index}-${form.id || 'new'}`} className="flex items-center gap-2">
                  <Input
                    value={choice}
                    placeholder={`Choix ${index + 1}`}
                    onChange={(e) => updateChoice(index, e.target.value)}
                    className="flex-1"
                  />
                  <Button
                    type="button"
                    variant="danger"
                    size="sm"
                    onClick={() => removeChoice(index)}
                    disabled={form.choices.length <= 2}
                  >
                    Retirer
                  </Button>
                </div>
              ))}
            </div>
          )}

          <Input
            label="Bonne reponse"
            value={form.correct_answer}
            onChange={(e) => setForm((prev) => ({ ...prev, correct_answer: e.target.value }))}
            required
          />

          <Input
            label="Curriculum tag"
            placeholder="BF_CP1_LANGAGE_LECTURE"
            value={form.curriculum_tag}
            onChange={(e) => setForm((prev) => ({ ...prev, curriculum_tag: e.target.value }))}
          />

          <div className="flex items-center gap-2">
            <Button type="submit" isLoading={saving}>
              {form.id ? 'Mettre a jour' : 'Creer l exercice'}
            </Button>
            <Button type="button" variant="ghost" onClick={resetForm}>
              Annuler
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
