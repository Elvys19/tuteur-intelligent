import React, { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  deleteAdminLesson,
  getAdminLessons,
} from '../../services/api';
import Card from '../../components/ui/Card';
import Button from '../../components/ui/Button';
import Input from '../../components/ui/Input';
import Alert from '../../components/ui/Alert';
import Spinner from '../../components/ui/Spinner';
import EmptyState from '../../components/ui/EmptyState';

export default function AdminCoursesPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [flash, setFlash] = useState(null);
  const [search, setSearch] = useState('');
  const [lessons, setLessons] = useState([]);

  const loadLessons = () => {
    setLoading(true);
    setError('');
    getAdminLessons()
      .then((res) => setLessons(Array.isArray(res.data) ? res.data : []))
      .catch((err) => setError(err.response?.data?.detail || 'Erreur lors du chargement des cours.'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadLessons();
  }, []);

  const filteredLessons = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return lessons;
    return lessons.filter((lesson) => {
      const title = String(lesson.title || '').toLowerCase();
      const levelName = String(lesson.level_name || '').toLowerCase();
      const subjectName = String(lesson.subject_name || '').toLowerCase();
      return title.includes(query) || levelName.includes(query) || subjectName.includes(query);
    });
  }, [lessons, search]);

  const handleDelete = async (lesson) => {
    const confirmed = window.confirm(`Confirmer la suppression du cours "${lesson.title}" ?`);
    if (!confirmed) return;

    setFlash(null);
    try {
      await deleteAdminLesson(lesson.id);
      setFlash({ type: 'success', text: 'Cours supprime avec succes.' });
      loadLessons();
    } catch (err) {
      setFlash({
        type: 'error',
        text: err.response?.data?.detail || 'Erreur lors de la suppression du cours.',
      });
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
      {error ? <Alert type="error">{error}</Alert> : null}
      {flash ? <Alert type={flash.type}>{flash.text}</Alert> : null}

      <Card className="border-emerald-100">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Gestion des cours</h2>
            <p className="text-sm text-slate-600">Liste, ajout, modification et suppression des cours.</p>
          </div>
          <Link to="/admin/cours/new">
            <Button>Ajouter un cours</Button>
          </Link>
        </div>
      </Card>

      <Card className="border-sky-100">
        <Input
          label="Rechercher"
          placeholder="Titre, niveau ou matiere"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </Card>

      <Card className="border-slate-100">
        {!filteredLessons.length ? (
          <EmptyState
            title="Aucun cours"
            description="Aucun cours ne correspond a votre recherche."
          />
        ) : (
          <div className="space-y-3">
            {filteredLessons.map((lesson) => (
              <div key={lesson.id} className="rounded-2xl border border-slate-100 bg-white p-4 shadow-sm">
                <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                  <div>
                    <h3 className="font-semibold text-slate-900">{lesson.title}</h3>
                    <p className="text-xs text-slate-500">
                      {lesson.level_name || 'Niveau inconnu'} | {lesson.subject_name || 'Matiere inconnue'}
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <Link to={`/admin/cours/${lesson.id}/edit`}>
                      <Button size="sm" variant="secondary">Modifier</Button>
                    </Link>
                    <Button size="sm" variant="danger" onClick={() => handleDelete(lesson)}>Supprimer</Button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
