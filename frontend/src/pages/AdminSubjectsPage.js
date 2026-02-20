import React, { useEffect, useMemo, useState } from 'react';
import api from '../services/api';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import Alert from '../components/ui/Alert';
import Spinner from '../components/ui/Spinner';

const INITIAL_FORM = { id: null, name: '', level: '' };

export default function AdminSubjectsPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [flash, setFlash] = useState(null);
  const [levels, setLevels] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [search, setSearch] = useState('');
  const [levelFilter, setLevelFilter] = useState('');
  const [form, setForm] = useState(INITIAL_FORM);

  const levelNameById = useMemo(() => {
    const map = new Map();
    levels.forEach((level) => map.set(level.id, level.name));
    return map;
  }, [levels]);

  const loadData = () => {
    setLoading(true);
    setError(null);
    Promise.all([api.get('/admin/levels/'), api.get('/admin/subjects/')])
      .then(([levelsRes, subjectsRes]) => {
        setLevels(levelsRes.data || []);
        setSubjects(subjectsRes.data || []);
      })
      .catch((err) => setError(err.response?.data?.detail || err.message || 'Erreur de chargement des matieres'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadData();
  }, []);

  const filtered = subjects.filter((s) => {
    const textOk = (s.name || '').toLowerCase().includes(search.toLowerCase());
    const levelOk = !levelFilter || String(s.level) === levelFilter;
    return textOk && levelOk;
  });

  const submit = (e) => {
    e.preventDefault();
    const payload = { name: form.name.trim(), level: Number(form.level) };
    const req = form.id ? api.patch(`/admin/subjects/${form.id}/`, payload) : api.post('/admin/subjects/', payload);
    req
      .then(() => {
        setFlash({ type: 'success', text: form.id ? 'Matiere modifiee.' : 'Matiere ajoutee.' });
        setForm(INITIAL_FORM);
        loadData();
      })
      .catch((err) => {
        setFlash({
          type: 'error',
          text: err.response?.data?.detail || JSON.stringify(err.response?.data) || 'Erreur lors de la sauvegarde de la matiere',
        });
      });
  };

  const edit = (subject) => {
    setForm({ id: subject.id, name: subject.name || '', level: String(subject.level || '') });
  };

  const remove = (subject) => {
    if (!window.confirm(`Supprimer la matiere "${subject.name}" ?`)) return;
    api
      .delete(`/admin/subjects/${subject.id}/`)
      .then(() => {
        setFlash({ type: 'success', text: 'Matiere supprimee.' });
        if (form.id === subject.id) setForm(INITIAL_FORM);
        loadData();
      })
      .catch((err) => {
        setFlash({
          type: 'error',
          text: err.response?.data?.detail || JSON.stringify(err.response?.data) || 'Erreur lors de la suppression de la matiere',
        });
      });
  };

  if (loading) return <div className="text-center py-12"><Spinner /></div>;
  if (error) return <Alert type="error">{error}</Alert>;

  return (
    <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
      <Card className="border-emerald-100">
        <div className="space-y-4">
          <h2 className="text-xl font-semibold">{form.id ? 'Modifier une matiere' : 'Nouvelle matiere'}</h2>
          {flash && <Alert type={flash.type}>{flash.text}</Alert>}
          <form className="space-y-3" onSubmit={submit}>
            <Input label="Nom de la matiere" value={form.name} onChange={(e) => setForm((p) => ({ ...p, name: e.target.value }))} required />
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Niveau</label>
              <select
                className="w-full rounded-2xl border border-gray-200 bg-white px-4 py-2 text-sm"
                value={form.level}
                onChange={(e) => setForm((p) => ({ ...p, level: e.target.value }))}
                required
              >
                <option value="">Choisir un niveau</option>
                {levels.map((level) => (
                  <option key={level.id} value={level.id}>
                    {level.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="flex gap-2">
              <Button type="submit" className="rounded-full">{form.id ? 'Enregistrer' : 'Ajouter'}</Button>
              {form.id && <Button type="button" variant="ghost" onClick={() => setForm(INITIAL_FORM)}>Annuler</Button>}
            </div>
          </form>
        </div>
      </Card>

      <Card className="border-blue-100">
        <div className="space-y-3">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            <Input placeholder="Rechercher une matiere..." value={search} onChange={(e) => setSearch(e.target.value)} />
            <select
              className="w-full rounded-2xl border border-gray-200 bg-white px-4 py-2 text-sm"
              value={levelFilter}
              onChange={(e) => setLevelFilter(e.target.value)}
            >
              <option value="">Tous les niveaux</option>
              {levels.map((level) => (
                <option key={level.id} value={level.id}>
                  {level.name}
                </option>
              ))}
            </select>
          </div>
          <div className="max-h-[34rem] overflow-auto space-y-2">
            {filtered.map((subject) => (
              <div key={subject.id} className="rounded-2xl border border-slate-100 p-3 flex items-center justify-between gap-2">
                <div>
                  <div className="font-semibold">{subject.name}</div>
                  <div className="text-xs text-slate-500">{levelNameById.get(subject.level) || 'Niveau inconnu'}</div>
                </div>
                <div className="flex gap-2">
                  <Button size="sm" variant="secondary" onClick={() => edit(subject)}>Modifier</Button>
                  <Button size="sm" variant="danger" onClick={() => remove(subject)}>Supprimer</Button>
                </div>
              </div>
            ))}
            {!filtered.length && <div className="text-sm text-slate-500">Aucune matiere trouvee.</div>}
          </div>
        </div>
      </Card>
    </div>
  );
}
