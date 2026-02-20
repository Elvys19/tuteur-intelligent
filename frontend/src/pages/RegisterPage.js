import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { register } from '../services/api';
import Alert from '../components/ui/Alert';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import PasswordField from '../components/ui/PasswordField';

const isDev = process.env.NODE_ENV === 'development';

function normalizeFieldErrors(data) {
  if (!data || typeof data !== 'object') return {};
  if (data.errors && typeof data.errors === 'object') return data.errors;
  return data;
}

export default function RegisterPage() {
  const [form, setForm] = useState({
    username: '',
    email: '',
    password: '',
    confirm_password: '',
    first_name: '',
    last_name: '',
  });

  const [fieldErrors, setFieldErrors] = useState({});
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const setField = (key, value) => {
    setForm((prev) => ({ ...prev, [key]: value }));
    setFieldErrors((prev) => ({ ...prev, [key]: null }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (loading) return;

    setLoading(true);
    setError(null);
    setFieldErrors({});

    if (form.password !== form.confirm_password) {
      setFieldErrors({ confirm_password: ['Les mots de passe ne correspondent pas.'] });
      setLoading(false);
      return;
    }

    const payload = {
      username: form.username.trim(),
      email: form.email.trim(),
      password: form.password,
      first_name: form.first_name.trim(),
      last_name: form.last_name.trim(),
    };

    if (isDev) {
      // eslint-disable-next-line no-console
      console.info('[REGISTER] payload', { ...payload, password: '***' });
    }

    try {
      await register(payload);
      navigate('/login', { replace: true });
    } catch (err) {
      const data = err.response?.data || {};
      const normalizedErrors = normalizeFieldErrors(data);
      setError(data.detail || err.message || 'Echec de l inscription.');

      setFieldErrors(normalizedErrors);

      if (isDev) {
        // eslint-disable-next-line no-console
        console.error('[REGISTER] echec inscription', err?.response?.status, data);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-sky-50 via-emerald-50 to-amber-50 px-4 py-8 sm:py-12">
      <div className="mx-auto grid w-full max-w-5xl grid-cols-1 gap-6 lg:grid-cols-2">
        <section className="rounded-3xl border border-sky-100 bg-white/80 p-6 shadow-sm backdrop-blur sm:p-8">
          <p className="text-sm font-semibold uppercase tracking-wide text-sky-700">Espace eleve</p>
          <h1 className="mt-2 text-3xl font-bold text-slate-900 sm:text-4xl">Inscription</h1>
          <p className="mt-3 text-sm text-slate-600">Creez votre profil eleve complet pour demarrer votre apprentissage.</p>
        </section>

        <Card className="border-slate-100 bg-white/90 backdrop-blur">
          <div className="space-y-4">
            <h2 className="text-2xl font-semibold text-slate-900">Creer mon compte</h2>

            {error ? <Alert type="error">{typeof error === 'string' ? error : JSON.stringify(error)}</Alert> : null}

            <form onSubmit={handleSubmit} className="space-y-3">
              <Input label="Nom d utilisateur" value={form.username} onChange={(e) => setField('username', e.target.value)} required />
              {fieldErrors.username && <p className="text-sm text-red-600">{fieldErrors.username[0]}</p>}

              <Input label="Adresse email" type="email" value={form.email} onChange={(e) => setField('email', e.target.value)} />
              {fieldErrors.email && <p className="text-sm text-red-600">{fieldErrors.email[0]}</p>}

              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <div>
                  <Input label="Prenom" value={form.first_name} onChange={(e) => setField('first_name', e.target.value)} required />
                  {fieldErrors.first_name && <p className="text-sm text-red-600">{fieldErrors.first_name[0]}</p>}
                </div>
                <div>
                  <Input label="Nom" value={form.last_name} onChange={(e) => setField('last_name', e.target.value)} required />
                  {fieldErrors.last_name && <p className="text-sm text-red-600">{fieldErrors.last_name[0]}</p>}
                </div>
              </div>

              <PasswordField
                label="Mot de passe"
                value={form.password}
                onChange={(e) => setField('password', e.target.value)}
                placeholder="Minimum 8 caracteres"
                name="password"
                autoComplete="new-password"
                required
                error={fieldErrors.password ? fieldErrors.password[0] : null}
              />

              <PasswordField
                label="Confirmer le mot de passe"
                value={form.confirm_password}
                onChange={(e) => setField('confirm_password', e.target.value)}
                placeholder="Retape ton mot de passe"
                name="confirm_password"
                autoComplete="new-password"
                required
                error={fieldErrors.confirm_password ? fieldErrors.confirm_password[0] : null}
              />

              <Button
                type="submit"
                isLoading={loading}
                disabled={loading}
                className="w-full justify-center rounded-full"
              >
                S inscrire
              </Button>
            </form>

            <p className="text-sm text-slate-600">
              Vous avez deja un compte ?{' '}
              <Link to="/login" className="font-semibold text-sky-700 hover:text-sky-800">
                Se connecter
              </Link>
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
}
