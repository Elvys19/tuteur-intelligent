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
  level: '',
  subject: '',
  title: '',
  description: '',
  summary: '',
  order_index: 1,
  estimated_duration_minutes: 30,
  objectives_json: '[]',
  visual_assets_json: '[]',
  content: '',
};

export default function AdminLessonsPage() {
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [flash, setFlash] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const [levels, setLevels] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [lessons, setLessons] = useState([]);

  const [search, setSearch] = useState('');
  const [filterLevel, setFilterLevel] = useState('');
  const [filterSubject, setFilterSubject] = useState('');
  const [filterLesson, setFilterLesson] = useState('');

  const [form, setForm] = useState(INITIAL_FORM);
  const [showPreview, setShowPreview] = useState(false);

  const subjectLabelById = useMemo(() => {
    const map = new Map();
    subjects.forEach((s) => map.set(String(s.id), s.name));
    return map;
  }, [subjects]);

  const levelLabelById = useMemo(() => {
    const map = new Map();
    levels.forEach((l) => map.set(String(l.id), l.name));
    return map;
  }, [levels]);

  const subjectsByLevel = useMemo(() => {
    if (!filterLevel) return subjects;
    return subjects.filter((subject) => String(subject.level) === String(filterLevel));
  }, [subjects, filterLevel]);

  const lessonsByFilterSubject = useMemo(() => {
    if (!filterSubject) return [];
    return lessons.filter((lesson) => String(lesson.subject) === String(filterSubject));
  }, [lessons, filterSubject]);

  const filteredSubjectsInForm = useMemo(() => {
    if (!form.level) return [];
    return subjects.filter((subject) => String(subject.level) === String(form.level));
  }, [subjects, form.level]);

  const filteredLessons = useMemo(() => {
    const query = search.trim().toLowerCase();
    return lessons.filter((lesson) => {
      const matchLevel = !filterLevel || String(subjects.find((s) => s.id === lesson.subject)?.level) === String(filterLevel);
      const matchSubject = !filterSubject || String(lesson.subject) === String(filterSubject);
      const matchLesson = !filterLesson || String(lesson.id) === String(filterLesson);
      const matchSearch = !query || String(lesson.title || '').toLowerCase().includes(query);
      return matchLevel && matchSubject && matchLesson && matchSearch;
    });
  }, [lessons, subjects, filterLevel, filterSubject, filterLesson, search]);

  const loadData = () => {
    setLoading(true);
    setError('');
    Promise.all([api.get('/admin/levels/'), api.get('/admin/subjects/'), api.get('/admin/lessons/')])
      .then(([levelsRes, subjectsRes, lessonsRes]) => {
        setLevels(Array.isArray(levelsRes.data) ? levelsRes.data : []);
        setSubjects(Array.isArray(subjectsRes.data) ? subjectsRes.data : []);
        setLessons(Array.isArray(lessonsRes.data) ? lessonsRes.data : []);
      })
      .catch((err) => setError(err.response?.data?.detail || 'Erreur de chargement des lecons.'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadData();
  }, []);

  const resetForm = () => {
    setForm(INITIAL_FORM);
    setShowPreview(false);
    setIsModalOpen(false);
  };

  const openCreate = () => {
    setFlash(null);
    setForm({
      ...INITIAL_FORM,
      level: filterLevel || '',
      subject: filterSubject || '',
    });
    setShowPreview(false);
    setIsModalOpen(true);
  };

  const openEdit = (lesson) => {
    const selectedSubject = subjects.find((subject) => subject.id === lesson.subject);
    setForm({
      id: lesson.id,
      level: selectedSubject ? String(selectedSubject.level) : '',
      subject: String(lesson.subject || ''),
      title: lesson.title || '',
      description: lesson.description || '',
      summary: lesson.summary || '',
      order_index: lesson.order_index || 1,
      estimated_duration_minutes: lesson.estimated_duration_minutes || 30,
      objectives_json: JSON.stringify(lesson.objectives_json || [], null, 2),
      visual_assets_json: JSON.stringify(lesson.visual_assets_json || [], null, 2),
      content: lesson.content || '',
    });
    setFlash(null);
    setShowPreview(false);
    setIsModalOpen(true);
  };

  const isContentEmpty = () => String(form.content || '').trim().length === 0;

  const submitLesson = (e) => {
    e.preventDefault();
    setSaving(true);
    setFlash(null);

    const payload = {
      title: form.title.trim(),
      subject: Number(form.subject),
      description: form.description.trim(),
      summary: form.summary.trim(),
      order_index: Number(form.order_index) || 1,
      estimated_duration_minutes: Number(form.estimated_duration_minutes) || 30,
      objectives_json: (() => {
        try { return JSON.parse(form.objectives_json || '[]'); } catch { return []; }
      })(),
      visual_assets_json: (() => {
        try { return JSON.parse(form.visual_assets_json || '[]'); } catch { return []; }
      })(),
      content: form.content.trim(),
    };

    const request = form.id
      ? api.patch(`/admin/lessons/${form.id}/`, payload)
      : api.post('/admin/lessons/', payload);

    request
      .then(() => {
        setFlash({
          type: 'success',
          text: form.id ? 'Lecon modifiee avec succes.' : 'Lecon creee avec succes.',
        });
        resetForm();
        loadData();
      })
      .catch((err) => {
        setFlash({
          type: 'error',
          text: err.response?.data?.detail || 'Erreur lors de la sauvegarde de la lecon.',
        });
      })
      .finally(() => setSaving(false));
  };

  const deleteLesson = (lesson) => {
    if (!window.confirm(`Confirmer la suppression de la lecon "${lesson.title}" ?`)) return;
    setFlash(null);
    api
      .delete(`/admin/lessons/${lesson.id}/`)
      .then(() => {
        setFlash({ type: 'success', text: 'Lecon supprimee avec succes.' });
        if (String(filterLesson) === String(lesson.id)) setFilterLesson('');
        loadData();
      })
      .catch((err) => {
        setFlash({
          type: 'error',
          text: err.response?.data?.detail || 'Erreur lors de la suppression de la lecon.',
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

      <Card className="border-emerald-100">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Gestion des lecons</h2>
            <p className="text-sm text-slate-600">
              Creez, modifiez et supprimez les lecons sans toucher aux exercices.
            </p>
          </div>
          <Button onClick={openCreate}>Creer une lecon</Button>
        </div>
      </Card>

      <Card className="border-sky-100">
        <div className="grid grid-cols-1 gap-3 lg:grid-cols-4">
          <Select
            label="Filtre niveau"
            value={filterLevel}
            onChange={(e) => {
              setFilterLevel(e.target.value);
              setFilterSubject('');
              setFilterLesson('');
            }}
          >
            <option value="">Tous les niveaux</option>
            {levels.map((level) => (
              <option key={level.id} value={level.id}>
                {level.name}
              </option>
            ))}
          </Select>

          <Select
            label="Filtre matiere"
            value={filterSubject}
            onChange={(e) => {
              setFilterSubject(e.target.value);
              setFilterLesson('');
            }}
            disabled={!filterLevel}
          >
            <option value="">Toutes les matieres</option>
            {subjectsByLevel.map((subject) => (
              <option key={subject.id} value={subject.id}>
                {subject.name}
              </option>
            ))}
          </Select>

          <Select
            label="Filtre lecon"
            value={filterLesson}
            onChange={(e) => setFilterLesson(e.target.value)}
            disabled={!filterSubject}
          >
            <option value="">Toutes les lecons</option>
            {lessonsByFilterSubject.map((lesson) => (
              <option key={lesson.id} value={lesson.id}>
                {lesson.title}
              </option>
            ))}
          </Select>

          <Input
            label="Recherche titre"
            placeholder="Ex: Addition posee"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </Card>

      <Card className="border-slate-100">
        {!filteredLessons.length ? (
          <EmptyState
            title="Aucune lecon disponible"
            description="Ajustez les filtres ou ajoutez une nouvelle lecon."
          />
        ) : (
          <div className="space-y-3">
            {filteredLessons.map((lesson) => {
              const subject = subjects.find((s) => s.id === lesson.subject);
              const levelName = subject ? levelLabelById.get(String(subject.level)) : 'Niveau inconnu';
              const subjectName = subjectLabelById.get(String(lesson.subject)) || 'Matiere inconnue';
              return (
                <div
                  key={lesson.id}
                  className="rounded-2xl border border-slate-100 bg-white p-4 shadow-sm"
                >
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                    <div>
                      <h3 className="font-semibold text-slate-900">{lesson.title}</h3>
                      <p className="text-xs text-slate-500">
                        {levelName} | {subjectName}
                      </p>
                    </div>
                    <div className="flex flex-wrap items-center gap-2">
                      <Button variant="secondary" size="sm" onClick={() => openEdit(lesson)}>
                        Modifier
                      </Button>
                      <Button variant="danger" size="sm" onClick={() => deleteLesson(lesson)}>
                        Supprimer
                      </Button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </Card>

      <Modal
        isOpen={isModalOpen}
        title={form.id ? 'Modifier la lecon' : 'Creer une lecon'}
        onClose={resetForm}
      >
        <form className="space-y-4" onSubmit={submitLesson}>
          <Select
            label="Niveau"
            value={form.level}
            onChange={(e) => setForm((prev) => ({ ...prev, level: e.target.value, subject: '' }))}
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
            value={form.subject}
            onChange={(e) => setForm((prev) => ({ ...prev, subject: e.target.value }))}
            required
            disabled={!form.level}
          >
            <option value="">Choisir une matiere</option>
            {filteredSubjectsInForm.map((subject) => (
              <option key={subject.id} value={subject.id}>
                {subject.name}
              </option>
            ))}
          </Select>

          <Input
            label="Titre"
            value={form.title}
            onChange={(e) => setForm((prev) => ({ ...prev, title: e.target.value }))}
            required
          />
          <Input
            label="Description courte"
            value={form.description}
            onChange={(e) => setForm((prev) => ({ ...prev, description: e.target.value }))}
          />
          <Input
            label="Resume"
            value={form.summary}
            onChange={(e) => setForm((prev) => ({ ...prev, summary: e.target.value }))}
          />
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <Input
              label="Ordre"
              type="number"
              min="1"
              value={form.order_index}
              onChange={(e) => setForm((prev) => ({ ...prev, order_index: e.target.value }))}
            />
            <Input
              label="Duree (minutes)"
              type="number"
              min="1"
              value={form.estimated_duration_minutes}
              onChange={(e) => setForm((prev) => ({ ...prev, estimated_duration_minutes: e.target.value }))}
            />
          </div>

          <div>
            <label className="mb-1 block text-sm font-medium text-gray-700">Objectifs JSON</label>
            <textarea
              value={form.objectives_json}
              onChange={(e) => setForm((prev) => ({ ...prev, objectives_json: e.target.value }))}
              rows={4}
              className="w-full rounded-2xl border border-gray-200 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-4 focus:ring-emerald-100"
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium text-gray-700">Illustrations JSON</label>
            <textarea
              value={form.visual_assets_json}
              onChange={(e) => setForm((prev) => ({ ...prev, visual_assets_json: e.target.value }))}
              rows={5}
              className="w-full rounded-2xl border border-gray-200 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-4 focus:ring-emerald-100"
            />
          </div>

          <div>
            <div className="mb-2 flex items-center justify-between">
              <label className="block text-sm font-medium text-gray-700">
                Contenu (Markdown ou texte)
              </label>
              <Button
                type="button"
                size="sm"
                variant="secondary"
                onClick={() => setShowPreview((v) => !v)}
              >
                {showPreview ? 'Masquer apercu' : 'Voir apercu'}
              </Button>
            </div>

            <textarea
              value={form.content}
              onChange={(e) => setForm((prev) => ({ ...prev, content: e.target.value }))}
              rows={12}
              placeholder="Ecris le contenu de la lecon ici..."
              className="w-full rounded-2xl border border-gray-200 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-4 focus:ring-emerald-100"
            />
          </div>

          {showPreview && (
            <div className="rounded-2xl border border-emerald-100 bg-emerald-50 p-4">
              <p className="mb-2 text-sm font-semibold text-emerald-700">Apercu</p>
              <div className="prose max-w-none whitespace-pre-wrap text-sm">
                {form.content || 'Aucun contenu.'}
              </div>
            </div>
          )}

          {isContentEmpty() && <Alert type="error">Le contenu de la lecon est obligatoire.</Alert>}

          <div className="flex flex-wrap items-center gap-2">
            <Button type="submit" isLoading={saving} disabled={isContentEmpty()}>
              Enregistrer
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
