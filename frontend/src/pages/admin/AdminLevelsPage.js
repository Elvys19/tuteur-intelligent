import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import Card from '../../components/ui/Card';
import Button from '../../components/ui/Button';
import Input from '../../components/ui/Input';
import Spinner from '../../components/ui/Spinner';

export default function AdminLevelsPage() {
  const [levels, setLevels] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({ name: '', order: '', category: 'PRIMARY' });

  useEffect(() => {
    fetchLevels();
  }, []);

  const fetchLevels = async () => {
    try {
      setLoading(true);
      const response = await api.get('/admin/levels/');
      setLevels(response.data.results || response.data);
    } catch (error) {
      console.error('Erreur lors du chargement des niveaux:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await api.put(`/admin/levels/${editingId}/`, formData);
      } else {
        await api.post('/admin/levels/', formData);
      }
      setFormData({ name: '', order: '', category: 'PRIMARY' });
      setEditingId(null);
      setShowForm(false);
      fetchLevels();
    } catch (error) {
      console.error('Erreur:', error);
      alert('Erreur lors de la sauvegarde');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Êtes-vous sûr?')) return;
    try {
      await api.delete(`/admin/levels/${id}/`);
      fetchLevels();
    } catch (error) {
      console.error('Erreur:', error);
      alert('Erreur lors de la suppression');
    }
  };

  const handleEdit = (level) => {
    setFormData(level);
    setEditingId(level.id);
    setShowForm(true);
  };

  if (loading) return <Spinner />;

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white">Gestion des Niveaux</h2>
        <Button
          variant="primary"
          size="lg"
          onClick={() => {
            setShowForm(!showForm);
            setEditingId(null);
            setFormData({ name: '', order: '', category: 'PRIMARY' });
          }}
        >
          {showForm ? '✕ Annuler' : '➕ Nouveau Niveau'}
        </Button>
      </div>

      {showForm && (
        <Card header={editingId ? 'Modifier le Niveau' : 'Créer un Nouveau Niveau'}>
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Nom"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              required
            />
            <Input
              label="Ordre"
              type="number"
              value={formData.order}
              onChange={(e) => setFormData({ ...formData, order: parseInt(e.target.value) })}
              required
            />
            <div>
              <label className="block text-sm font-medium text-slate-900 dark:text-white mb-2">
                Catégorie
              </label>
              <select
                className="w-full rounded-2xl border border-gray-200 dark:border-slate-700 bg-white dark:bg-slate-800 dark:text-white px-4 py-2"
                value={formData.category}
                onChange={(e) => setFormData({ ...formData, category: e.target.value })}
              >
                <option value="PRIMARY">Primaire</option>
                <option value="MIDDLE">Collège</option>
                <option value="HIGH">Lycée</option>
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
        {levels.map((level) => (
          <Card key={level.id} className="hover:shadow-lg transition">
            <div className="space-y-3">
              <h3 className="text-lg font-bold text-slate-900 dark:text-white">{level.name}</h3>
              <div className="text-sm text-gray-600 dark:text-gray-400 space-y-1">
                <p>Ordre: {level.order}</p>
                <p>Catégorie: {level.category}</p>
              </div>
              <div className="flex gap-2 pt-2 border-t border-gray-200 dark:border-slate-700">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleEdit(level)}
                >
                  ✏️ Éditer
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onClick={() => handleDelete(level.id)}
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
