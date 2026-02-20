import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import Card from '../../components/ui/Card';
import Button from '../../components/ui/Button';
import Input from '../../components/ui/Input';
import Spinner from '../../components/ui/Spinner';

export default function AdminSubjectsPage() {
  const [subjects, setSubjects] = useState([]);
  const [levels, setLevels] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({ name: '', level: '' });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [subjectsRes, levelsRes] = await Promise.all([
        api.get('/admin/subjects/'),
        api.get('/admin/levels/'),
      ]);
      setSubjects(subjectsRes.data.results || subjectsRes.data);
      setLevels(levelsRes.data.results || levelsRes.data);
    } catch (error) {
      console.error('Erreur:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await api.put(`/admin/subjects/${editingId}/`, {
          name: formData.name,
          level: formData.level || undefined,
        });
      } else {
        await api.post('/admin/subjects/', {
          name: formData.name,
          level: formData.level,
        });
      }
      setFormData({ name: '', level: '' });
      setEditingId(null);
      setShowForm(false);
      fetchData();
    } catch (error) {
      console.error('Erreur:', error);
      alert('Erreur lors de la sauvegarde');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Êtes-vous sûr?')) return;
    try {
      await api.delete(`/admin/subjects/${id}/`);
      fetchData();
    } catch (error) {
      console.error('Erreur:', error);
      alert('Erreur lors de la suppression');
    }
  };

  const handleEdit = (subject) => {
    setFormData(subject);
    setEditingId(subject.id);
    setShowForm(true);
  };

  if (loading) return <Spinner />;

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white">Gestion des Matières</h2>
        <Button
          variant="primary"
          size="lg"
          onClick={() => {
            setShowForm(!showForm);
            setEditingId(null);
            setFormData({ name: '', level: '' });
          }}
        >
          {showForm ? '✕ Annuler' : '➕ Nouvelle Matière'}
        </Button>
      </div>

      {showForm && (
        <Card header={editingId ? 'Modifier la Matière' : 'Créer une Nouvelle Matière'}>
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Nom"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              required
            />
            <div>
              <label className="block text-sm font-medium text-slate-900 dark:text-white mb-2">
                Niveau
              </label>
              <select
                className="w-full rounded-2xl border border-gray-200 dark:border-slate-700 bg-white dark:bg-slate-800 dark:text-white px-4 py-2"
                value={formData.level}
                onChange={(e) => setFormData({ ...formData, level: parseInt(e.target.value) || '' })}
                required
              >
                <option value="">-- Sélectionner un niveau --</option>
                {levels.map((level) => (
                  <option key={level.id} value={level.id}>
                    {level.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="flex gap-3">
              <Button variant="primary" type="submit" size="lg">
                {editingId ? 'Mettre à jour' : 'Créer'}
              </Button>
              <Button
                variant="ghost"
                type="button"
                size="lg"
                onClick={() => {
                  setShowForm(false);
                  setEditingId(null);
                }}
              >
                Annuler
              </Button>
            </div>
          </form>
        </Card>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {subjects.map((subject) => (
          <Card key={subject.id} className="hover:shadow-lg transition">
            <div className="space-y-3">
              <h3 className="text-lg font-bold text-slate-900 dark:text-white">{subject.name}</h3>
              <div className="text-sm text-gray-600 dark:text-gray-400">
                <p>Niveau: {subject.level_name || `ID: ${subject.level}`}</p>
              </div>
              <div className="flex gap-2 pt-2 border-t border-gray-200 dark:border-slate-700">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleEdit(subject)}
                >
                  ✏️ Éditer
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onClick={() => handleDelete(subject.id)}
                >
                  🗑️ Supprimer
                </Button>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
