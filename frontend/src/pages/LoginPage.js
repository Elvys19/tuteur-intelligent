import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { login, setTokens } from '../services/api';
import Alert from '../components/ui/Alert';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import PasswordField from '../components/ui/PasswordField';
import { useAuth } from '../context/AuthContext';

const isDev = process.env.NODE_ENV === 'development';

export default function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { refreshAuth } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (loading) return;

    setError(null);
    setLoading(true);

    try {
      if (isDev) {
        // eslint-disable-next-line no-console
        console.log('[LOGIN] url', '/auth/login/');
        // eslint-disable-next-line no-console
        console.log('[LOGIN] payload', { username, password: '***' });
      }
      const authRes = await login({ username, password });
      const authData = authRes.data || {};
      const token = authData.access;
      const refresh = authData.refresh || null;
      if (!token) {
        throw new Error('Reponse de connexion invalide: token manquant.');
      }
      localStorage.removeItem('token');
      localStorage.removeItem('tuteur_token');
      localStorage.removeItem('authToken');
      localStorage.removeItem('tuteur_refresh_token');
      setTokens(token, refresh);
      const authUser = await refreshAuth().catch(() => null);
      if (authUser?.isAdmin === true) {
        navigate('/admin', { replace: true });
      } else {
        navigate('/levels', { replace: true });
      }
    } catch (err) {
      if (isDev) {
        // eslint-disable-next-line no-console
        console.error('[LOGIN] echec', {
          url: '/auth/login/',
          status: err?.response?.status,
          data: err?.response?.data || err?.message,
        });
      }
      if (err.response?.status === 429) {
        setError('Service surcharge. Reessaie dans quelques secondes.');
      } else if (err.response?.status === 401) {
        setError('Identifiants invalides. Verifie ton nom d utilisateur et ton mot de passe.');
      } else {
        const details = err.response?.data?.detail || err.response?.data?.error;
        setError(details || err.message || 'Echec de la connexion.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-sky-50 to-orange-50 px-4 py-8 sm:py-12">
      <div className="mx-auto grid w-full max-w-5xl grid-cols-1 gap-6 lg:grid-cols-2">
        <section className="rounded-3xl border border-emerald-100 bg-white/80 p-6 shadow-sm backdrop-blur sm:p-8">
          <p className="text-sm font-semibold uppercase tracking-wide text-emerald-700">FunEdu</p>
          <h1 className="mt-2 text-3xl font-bold text-slate-900 sm:text-4xl">Connexion</h1>
          <p className="mt-3 text-sm text-slate-600">
            Reprenez vos cours, suivez vos progres et continuez votre apprentissage.
          </p>
          <div className="mt-6 space-y-3 text-sm text-slate-600">
            <div className="rounded-2xl border border-emerald-100 bg-emerald-50 px-4 py-3">Parcours clair et progressif</div>
            <div className="rounded-2xl border border-sky-100 bg-sky-50 px-4 py-3">Exercices rapides avec feedback immediat</div>
            <div className="rounded-2xl border border-orange-100 bg-orange-50 px-4 py-3">Interface mobile et desktop fluide</div>
          </div>
        </section>

        <Card className="border-slate-100 bg-white/90 backdrop-blur">
          <div className="space-y-4">
            <h2 className="text-2xl font-semibold text-slate-900">Bon retour</h2>
            <p className="text-sm text-slate-500">Connectez-vous pour acceder a votre espace d apprentissage.</p>

            {error && <Alert type="error">{typeof error === 'string' ? error : JSON.stringify(error)}</Alert>}

            <form onSubmit={handleSubmit} className="space-y-3">
              <Input
                label="Nom d utilisateur"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Votre identifiant"
                required
              />

              <PasswordField
                label="Mot de passe"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Votre mot de passe"
                name="password"
                autoComplete="current-password"
                required
              />

              <Button type="submit" isLoading={loading} disabled={loading} className="w-full justify-center rounded-full">
                Se connecter
              </Button>
            </form>

            <p className="text-sm text-slate-600">
              Pas encore de compte ?{' '}
              <Link to="/register" className="font-semibold text-emerald-700 hover:text-emerald-800">
                Creer un compte
              </Link>
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
}
