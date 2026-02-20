import React, { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  createAdminLesson,
  getAdminLessonById,
  getAdminLevels,
  getAdminSubjects,
  updateAdminLesson,
} from '../../services/api';
import Card from '../../components/ui/Card';
import Button from '../../components/ui/Button';
import Input from '../../components/ui/Input';
import Select from '../../components/ui/Select';
import Alert from '../../components/ui/Alert';
import Spinner from '../../components/ui/Spinner';
import BackButton from '../../components/ui/BackButton';

const INITIAL_FORM = {
  level: '',
  subject: '',
  title: '',
  content: '',
};

export default function AdminCourseFormPage() {
  const { id } = useParams();
  const isEdit = Boolean(id);
  const navigate = useNavigate();

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [fieldError, setFieldError] = useState('');

  const [levels, setLevels] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [form, setForm] = useState(INITIAL_FORM);

  useEffect(() => {
    let mounted = true;

    const load = async () => {
      setLoading(true);
      setError('');
      try {
        const [levelsRes, subjectsRes] = await Promise.all([getAdminLevels(), getAdminSubjects()]);
        if (!mounted) return;
        const allLevels = Array.isArray(levelsRes.data) ? levelsRes.data : [];
        const allSubjects = Array.isArray(subjectsRes.data) ? subjectsRes.data : [];
        setLevels(allLevels);
        setSubjects(allSubjects);

        if (isEdit) {
          const lessonRes = await getAdminLessonById(id);
          if (!mounted) return;
          const lesson = lessonRes.data || {};
          const selectedSubject = allSubjects.find((item) => String(item.id) === String(lesson.subject));
          setForm({
            level: selectedSubject ? String(selectedSubject.level) : '',
            subject: lesson.subject ? String(lesson.subject) : '',
            title: lesson.title || '',
            content: lesson.content || '',
          });
        }
      } catch (err) {
        if (!mounted) return;
        setError(err.response?.data?.detail || 'Impossible de charger le formulaire de cours.');
      } finally {
        if (mounted) setLoading(false);
      }
    };

    load();
    return () => {
      mounted = false;
    };
  }, [id, isEdit]);

  const subjectsForSelectedLevel = useMemo(() => {
    if (!form.level) return [];
    return subjects.filter((subject) => String(subject.level) === String(form.level));
  }, [subjects, form.level]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (saving) return;

    setSaving(true);
    setError('');
    setFieldError('');

    const title = String(form.title || '').trim();
    const content = String(form.content || '').trim();

    if (!form.level || !form.subject) {
      setFieldError('Le niveau et la matiere sont obligatoires.');
      setSaving(false);
      return;
    }
    if (!title || !content) {
      setFieldError('Le titre et le contenu du cours sont obligatoires.');
      setSaving(false);
      return;
    }

    const payload = {
      title,
      content,
      subject: Number(form.subject),
    };

    try {
      if (isEdit) {
        await updateAdminLesson(id, payload);
      } else {
        await createAdminLesson(payload);
      }
      navigate('/admin/cours', { replace: true });
    } catch (err) {
      const message = err.response?.data?.detail || 'Erreur lors de la sauvegarde du cours.';
      setError(message);
    } finally {
      setSaving(false);
    }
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
      <Card className="border-emerald-100">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">{isEdit ? 'Modifier un cours' : 'Nouveau cours'}</h2>
            <p className="text-sm text-slate-600">Remplissez les champs puis enregistrez.</p>
          </div>
          <BackButton to="/admin/cours" label="Retour a la liste" />
        </div>
      </Card>

      {error ? <Alert type="error">{error}</Alert> : null}
      {fieldError ? <Alert type="error">{fieldError}</Alert> : null}

      <Card className="border-slate-100">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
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
              {subjectsForSelectedLevel.map((subject) => (
                <option key={subject.id} value={subject.id}>
                  {subject.display_name || subject.name}
                </option>
              ))}
            </Select>
          </div>

          <Input
            label="Titre du cours"
            value={form.title}
            onChange={(e) => setForm((prev) => ({ ...prev, title: e.target.value }))}
            required
          />

          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700">Contenu du cours</label>
            <textarea
              value={form.content}
              onChange={(e) => setForm((prev) => ({ ...prev, content: e.target.value }))}
              rows={14}
              className="w-full rounded-2xl border border-gray-200 bg-white px-4 py-2.5 text-sm focus:outline-none focus:ring-4 focus:ring-emerald-100"
              placeholder="Ecrivez ici le contenu pedagogique du cours..."
              required
            />
          </div>

          <div className="flex flex-wrap gap-2">
            <Button type="submit" isLoading={saving}>
              {isEdit ? 'Mettre a jour' : 'Creer le cours'}
            </Button>
            <Link to="/admin/cours">
              <Button type="button" variant="ghost">Annuler</Button>
            </Link>
          </div>
        </form>
      </Card>
    </div>
  );
}
