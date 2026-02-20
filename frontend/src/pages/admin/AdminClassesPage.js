import React, { useEffect, useMemo, useState } from 'react';
import api from '../../services/api';
import Card from '../../components/ui/Card';
import Input from '../../components/ui/Input';
import Select from '../../components/ui/Select';
import Button from '../../components/ui/Button';
import Alert from '../../components/ui/Alert';
import Spinner from '../../components/ui/Spinner';
import EmptyState from '../../components/ui/EmptyState';

const INITIAL_CLASS_FORM = { name: '', level: '' };
const INITIAL_STUDENT_FORM = { user_id: '', email: '' };
const INITIAL_ASSIGNMENT_FORM = { subject_id: '', lesson_id: '', notes: '' };

export default function AdminClassesPage() {
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [flash, setFlash] = useState(null);

  const [levels, setLevels] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [lessons, setLessons] = useState([]);
  const [classes, setClasses] = useState([]);
  const [selectedClassId, setSelectedClassId] = useState('');
  const [classDetail, setClassDetail] = useState(null);

  const [classForm, setClassForm] = useState(INITIAL_CLASS_FORM);
  const [studentForm, setStudentForm] = useState(INITIAL_STUDENT_FORM);
  const [assignmentForm, setAssignmentForm] = useState(INITIAL_ASSIGNMENT_FORM);

  const selectedClass = useMemo(
    () => classes.find((item) => String(item.id) === String(selectedClassId)) || null,
    [classes, selectedClassId]
  );

  const filteredLessons = useMemo(() => {
    if (!assignmentForm.subject_id) return lessons;
    return lessons.filter((lesson) => String(lesson.subject) === String(assignmentForm.subject_id));
  }, [lessons, assignmentForm.subject_id]);

  const loadReferenceData = () =>
    Promise.all([
      api.get('/admin/levels/'),
      api.get('/admin/subjects/'),
      api.get('/admin/lessons/'),
      api.get('/admin/classes/'),
    ]).then(([levelsRes, subjectsRes, lessonsRes, classesRes]) => {
      const nextClasses = classesRes.data || [];
      setLevels(levelsRes.data || []);
      setSubjects(subjectsRes.data || []);
      setLessons(lessonsRes.data || []);
      setClasses(nextClasses);
      if (!selectedClassId && nextClasses.length) {
        setSelectedClassId(String(nextClasses[0].id));
      }
      if (selectedClassId && !nextClasses.find((item) => String(item.id) === String(selectedClassId))) {
        setSelectedClassId(nextClasses.length ? String(nextClasses[0].id) : '');
      }
    });

  const loadClassDetail = (classId) => {
    if (!classId) {
      setClassDetail(null);
      return Promise.resolve();
    }
    return api
      .get(`/admin/classes/${classId}/`)
      .then((res) => setClassDetail(res.data || null))
      .catch((err) => {
        setClassDetail(null);
        setError(err.response?.data?.detail || 'Erreur de chargement de la classe.');
      });
  };

  useEffect(() => {
    setLoading(true);
    setError('');
    loadReferenceData()
      .catch((err) => setError(err.response?.data?.detail || 'Erreur de chargement des classes.'))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    loadClassDetail(selectedClassId);
  }, [selectedClassId]);

  const handleCreateClass = (e) => {
    e.preventDefault();
    setSaving(true);
    setFlash(null);
    setError('');

    api
      .post('/admin/classes/', {
        name: classForm.name.trim(),
        level: Number(classForm.level),
      })
      .then((res) => {
        setFlash({ type: 'success', text: 'Classe creee avec succes.' });
        setClassForm(INITIAL_CLASS_FORM);
        const createdId = String(res.data?.id || '');
        return loadReferenceData().then(() => {
          if (createdId) setSelectedClassId(createdId);
        });
      })
      .catch((err) => setError(err.response?.data?.detail || 'Impossible de creer la classe.'))
      .finally(() => setSaving(false));
  };

  const handleAddStudent = (e) => {
    e.preventDefault();
    if (!selectedClassId) return;
    setSaving(true);
    setFlash(null);
    setError('');

    const payload = { action: 'add' };
    if (studentForm.user_id) payload.user_id = Number(studentForm.user_id);
    if (studentForm.email) payload.email = studentForm.email.trim();

    api
      .post(`/admin/classes/${selectedClassId}/students/`, payload)
      .then((res) => {
        setFlash({ type: 'success', text: res.data?.detail || 'Eleve ajoute.' });
        setStudentForm(INITIAL_STUDENT_FORM);
        return loadClassDetail(selectedClassId);
      })
      .catch((err) => setError(err.response?.data?.detail || 'Impossible dajouter leleve.'))
      .finally(() => setSaving(false));
  };

  const handleRemoveStudent = (studentId) => {
    if (!selectedClassId) return;
    setSaving(true);
    setFlash(null);
    setError('');
    api
      .post(`/admin/classes/${selectedClassId}/students/`, {
        action: 'remove',
        user_id: studentId,
      })
      .then((res) => {
        setFlash({ type: 'success', text: res.data?.detail || 'Eleve retire.' });
        return loadClassDetail(selectedClassId);
      })
      .catch((err) => setError(err.response?.data?.detail || 'Impossible de retirer leleve.'))
      .finally(() => setSaving(false));
  };

  const handleAddAssignment = (e) => {
    e.preventDefault();
    if (!selectedClassId) return;
    setSaving(true);
    setFlash(null);
    setError('');

    const payload = { notes: assignmentForm.notes.trim() };
    if (assignmentForm.subject_id) payload.subject_id = Number(assignmentForm.subject_id);
    if (assignmentForm.lesson_id) payload.lesson_id = Number(assignmentForm.lesson_id);

    api
      .post(`/admin/classes/${selectedClassId}/assignments/`, payload)
      .then(() => {
        setFlash({ type: 'success', text: 'Affectation ajoutee.' });
        setAssignmentForm(INITIAL_ASSIGNMENT_FORM);
        return loadClassDetail(selectedClassId);
      })
      .catch((err) => setError(err.response?.data?.detail || 'Impossible dajouter laffectation.'))
      .finally(() => setSaving(false));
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
      {flash && <Alert type={flash.type}>{flash.text}</Alert>}

      <Card className="border-emerald-100">
        <h2 className="text-2xl font-bold text-slate-900">Gestion des classes</h2>
        <p className="mt-1 text-sm text-slate-600">Creer des classes, ajouter des eleves, et definir le programme.</p>
      </Card>

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
        <Card className="border-sky-100">
          <form className="space-y-3" onSubmit={handleCreateClass}>
            <h3 className="text-lg font-semibold text-slate-900">Nouvelle classe</h3>
            <Input
              label="Nom de la classe"
              placeholder="Ex: CP1 A"
              value={classForm.name}
              onChange={(e) => setClassForm((prev) => ({ ...prev, name: e.target.value }))}
              required
            />
            <Select
              label="Niveau"
              value={classForm.level}
              onChange={(e) => setClassForm((prev) => ({ ...prev, level: e.target.value }))}
              required
            >
              <option value="">Choisir un niveau</option>
              {levels.map((level) => (
                <option key={level.id} value={level.id}>
                  {level.name}
                </option>
              ))}
            </Select>
            <Button type="submit" isLoading={saving}>
              Creer la classe
            </Button>
          </form>
        </Card>

        <Card className="border-indigo-100 xl:col-span-2">
          <h3 className="text-lg font-semibold text-slate-900">Classes existantes</h3>
          {!classes.length ? (
            <EmptyState title="Aucune classe" description="Commence par creer une classe." />
          ) : (
            <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
              {classes.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setSelectedClassId(String(item.id))}
                  className={`rounded-2xl border p-3 text-left transition ${
                    String(item.id) === String(selectedClassId)
                      ? 'border-emerald-300 bg-emerald-50'
                      : 'border-slate-100 bg-white hover:border-slate-200'
                  }`}
                >
                  <p className="font-semibold text-slate-900">{item.name}</p>
                  <p className="text-xs text-slate-500">
                    {item.level_name} - {item.students_count || 0} eleve(s)
                  </p>
                </button>
              ))}
            </div>
          )}
        </Card>
      </div>

      {!selectedClass ? (
        <Card className="border-slate-100">
          <EmptyState title="Selectionner une classe" description="Choisis une classe pour gerer les eleves et les affectations." />
        </Card>
      ) : (
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <Card className="border-orange-100">
            <h3 className="text-lg font-semibold text-slate-900">Eleves de {selectedClass.name}</h3>
            <form className="mt-3 space-y-2" onSubmit={handleAddStudent}>
              <Input
                label="ID utilisateur (optionnel)"
                type="number"
                value={studentForm.user_id}
                onChange={(e) => setStudentForm((prev) => ({ ...prev, user_id: e.target.value }))}
              />
              <Input
                label="Email eleve (optionnel)"
                type="email"
                value={studentForm.email}
                onChange={(e) => setStudentForm((prev) => ({ ...prev, email: e.target.value }))}
              />
              <Button type="submit" isLoading={saving}>
                Ajouter eleve
              </Button>
            </form>

            <div className="mt-4 space-y-2">
              {(classDetail?.students || []).map((member) => (
                <div key={member.id} className="flex items-center justify-between rounded-2xl border border-slate-100 bg-white p-3">
                  <div>
                    <p className="font-semibold text-slate-900">{member.student_username}</p>
                    <p className="text-xs text-slate-500">{member.student_email || 'Sans email'}</p>
                  </div>
                  <Button size="sm" variant="danger" onClick={() => handleRemoveStudent(member.student)}>
                    Retirer
                  </Button>
                </div>
              ))}
              {!classDetail?.students?.length && <p className="text-sm text-slate-500">Aucun eleve dans cette classe.</p>}
            </div>
          </Card>

          <Card className="border-emerald-100">
            <h3 className="text-lg font-semibold text-slate-900">Affectations programme</h3>
            <form className="mt-3 space-y-2" onSubmit={handleAddAssignment}>
              <Select
                label="Matiere (optionnel)"
                value={assignmentForm.subject_id}
                onChange={(e) => setAssignmentForm((prev) => ({ ...prev, subject_id: e.target.value }))}
              >
                <option value="">Aucune matiere</option>
                {subjects.map((subject) => (
                  <option key={subject.id} value={subject.id}>
                    {subject.name}
                  </option>
                ))}
              </Select>
              <Select
                label="Lecon (optionnel)"
                value={assignmentForm.lesson_id}
                onChange={(e) => setAssignmentForm((prev) => ({ ...prev, lesson_id: e.target.value }))}
              >
                <option value="">Aucune lecon</option>
                {filteredLessons.map((lesson) => (
                  <option key={lesson.id} value={lesson.id}>
                    {lesson.title}
                  </option>
                ))}
              </Select>
              <Input
                label="Notes (optionnel)"
                value={assignmentForm.notes}
                onChange={(e) => setAssignmentForm((prev) => ({ ...prev, notes: e.target.value }))}
                placeholder="Consigne pour la classe..."
              />
              <Button type="submit" isLoading={saving}>
                Ajouter affectation
              </Button>
            </form>

            <div className="mt-4 space-y-2">
              {(classDetail?.assignments || []).map((assignment) => (
                <div key={assignment.id} className="rounded-2xl border border-slate-100 bg-white p-3">
                  <p className="font-semibold text-slate-900">{assignment.lesson_title || assignment.subject_name || 'Affectation'}</p>
                  <p className="text-xs text-slate-500">
                    Matiere: {assignment.subject_name || 'Non definie'} | Lecon: {assignment.lesson_title || 'Non definie'}
                  </p>
                  {assignment.notes ? <p className="mt-1 text-sm text-slate-700">{assignment.notes}</p> : null}
                </div>
              ))}
              {!classDetail?.assignments?.length && <p className="text-sm text-slate-500">Aucune affectation pour cette classe.</p>}
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
