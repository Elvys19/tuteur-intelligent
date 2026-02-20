import React, { useEffect, useState } from 'react';
import api from '../services/api';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import Alert from '../components/ui/Alert';
import Spinner from '../components/ui/Spinner';

const INITIAL_FORM = { id: null, name: '', order: 1, category: 'PRIMARY' };

export default function AdminLevelsPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [flash, setFlash] = useState(null);
  const [levels, setLevels] = useState([]);
  const [form, setForm] = useState(INITIAL_FORM);

  const loadLevels = () => {
    setLoading(true);
    setError(null);
    api
      .get('/admin/levels/')
      .then((res) => setLevels(res.data || []))
      .catch((err) => setError(err.response?.data?.detail || err.message || 'Erreur de chargement des niveaux'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadLevels();
  }, []);

  const submit = (e) => {
    e.preventDefault();
    const payload = {
      name: form.name.trim(),
      order: Number(form.order),
      category: form.category,
    };
    const req = form.id ? api.patch(`/admin/levels/${form.id}/`, payload) : api.post('/admin/levels/', payload);
    req
      .then(() => {
        setFlash({ type: 'success', text: form.id ? 'Niveau modifie.' : 'Niveau ajoute.' });
        setForm(INITIAL_FORM);
        loadLevels();
      })
      .catch((err) => {
        setFlash({
          type: 'error',
          text: err.response?.data?.detail || JSON.stringify(err.response?.data) || 'Erreur lors de la sauvegarde du niveau',
        });
      });
  };

  const edit = (level) => {
    setForm({
      id: level.id,
      name: level.name || '',
      order: level.order || 1,
      category: level.category || 'PRIMARY',
    });
  };

  const remove = (level) => {
    if (!window.confirm(`Supprimer le niveau "${level.name}" ?`)) return;
    api
      .delete(`/admin/levels/${level.id}/`)
      .then(() => {
        setFlash({ type: 'success', text: 'Niveau supprime.' });
        if (form.id === level.id) setForm(INITIAL_FORM);
        loadLevels();
      })
      .catch((err) => {
        setFlash({
          type: 'error',
          text: err.response?.data?.detail || JSON.stringify(err.response?.data) || 'Erreur lors de la suppression du niveau',
        });
      });
  };

  if (loading) return <div className="text-center py-12"><Spinner /></div>;
  if (error) return <Alert type="error">{error}</Alert>;

  return (
    <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
      <Card className="border-orange-100">
        <div className="space-y-4">
          <h2 className="text-xl font-semibold">{form.id ? 'Modifier un niveau' : 'Nouveau niveau'}</h2>
          {flash && <Alert type={flash.type}>{flash.text}</Alert>}
          <form onSubmit={submit} className="space-y-3">
            <Input label="Nom du niveau" value={form.name} onChange={(e) => setForm((p) => ({ ...p, name: e.target.value }))} required />
            <Input
              label="Ordre"
              type="number"
              value={form.order}
              onChange={(e) => setForm((p) => ({ ...p, order: e.target.value }))}
              required
            />
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Categorie</label>
              <select
                className="w-full rounded-2xl border border-gray-200 bg-white px-4 py-2 text-sm"
                value={form.category}
                onChange={(e) => setForm((p) => ({ ...p, category: e.target.value }))}
              >
                <option value="PRIMARY">Primaire</option>
                <option value="MIDDLE">College</option>
                <option value="HIGH">Lycee</option>
              </select>
            </div>
            <div className="flex gap-2">
              <Button type="submit" className="rounded-full">{form.id ? 'Enregistrer' : 'Ajouter'}</Button>
              {form.id && <Button type="button" variant="ghost" onClick={() => setForm(INITIAL_FORM)}>Annuler</Button>}
            </div>
          </form>
        </div>
      </Card>
      <Card className="border-slate-100">
        <div className="space-y-2 max-h-[34rem] overflow-auto">
          {levels.map((level) => (
            <div key={level.id} className="rounded-2xl border border-slate-100 p-3 flex items-center justify-between gap-2">
              <div>
                <div className="font-semibold">{level.name}</div>
                <div className="text-xs text-slate-500">{level.category} • ordre {level.order}</div>
              </div>
              <div className="flex gap-2">
                <Button size="sm" variant="secondary" onClick={() => edit(level)}>Modifier</Button>
                <Button size="sm" variant="danger" onClick={() => remove(level)}>Supprimer</Button>
              </div>
            </div>
          ))}
          {!levels.length && <div className="text-sm text-slate-500">Aucun niveau trouve.</div>}
        </div>
      </Card>
    </div>
  );
}
