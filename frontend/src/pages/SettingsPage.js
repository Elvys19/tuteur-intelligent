import React, { useEffect, useMemo, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import api from '../services/api';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import Alert from '../components/ui/Alert';

export default function SettingsPage() {
  const { user, refreshAuth } = useAuth();
  const { isDark, toggleTheme } = useTheme();

  const [flash, setFlash] = useState(null);
  const [saving, setSaving] = useState(false);
  const [profile, setProfile] = useState({
    fullName: '',
    bio: '',
    notificationsEnabled: true,
    emailNotifications: true,
  });

  useEffect(() => {
    setProfile({
      fullName: user?.fullName || '',
      bio: user?.bio || '',
      notificationsEnabled: true,
      emailNotifications: true,
    });
  }, [user]);

  const previewColors = useMemo(
    () => ({
      background: isDark ? '#0f172a' : '#ffffff',
      border: isDark ? '#1e293b' : '#dbeafe',
      text: isDark ? '#e2e8f0' : '#1e293b',
    }),
    [isDark]
  );

  const saveProfile = async () => {
    setFlash(null);
    setSaving(true);
    try {
      await api.put('/user/profile/', {
        full_name: profile.fullName,
        bio: profile.bio,
        notifications_enabled: profile.notificationsEnabled,
        email_notifications: profile.emailNotifications,
        theme: isDark ? 'dark' : 'light',
      });
      await refreshAuth();
      setFlash({ type: 'success', text: 'Parametres enregistres avec succes.' });
    } catch (err) {
      setFlash({
        type: 'error',
        text: err.response?.data?.detail || JSON.stringify(err.response?.data) || 'Erreur lors de la sauvegarde des parametres',
      });
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-emerald-100 bg-gradient-to-br from-emerald-50 via-blue-50 to-orange-50 p-6 shadow-sm">
        <p className="text-sm font-medium text-emerald-700">Dashboard / Parametres</p>
        <h1 className="mt-1 text-3xl font-bold text-slate-900">Parametres du compte</h1>
        <p className="mt-2 text-sm text-slate-600">Personnalisez votre experience d apprentissage.</p>
      </section>

      {flash && <Alert type={flash.type}>{flash.text}</Alert>}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <Card className="border-emerald-100" id="profile">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">Profil utilisateur</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <Input label="Nom complet" value={profile.fullName} onChange={(e) => setProfile((p) => ({ ...p, fullName: e.target.value }))} />
              <Input label="Email" value={user?.email || ''} disabled />
            </div>
            <div className="mt-3">
              <label className="block text-sm font-medium text-gray-700 mb-1">Bio</label>
              <textarea
                rows="4"
                className="w-full rounded-2xl border border-gray-200 bg-white px-4 py-3 text-sm"
                value={profile.bio}
                onChange={(e) => setProfile((p) => ({ ...p, bio: e.target.value }))}
              />
            </div>
          </Card>

          <Card className="border-blue-100" id="notifications">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">Notifications</h2>
            <ToggleRow
              label="Notifications generales"
              description="Recevoir les informations importantes sur votre compte."
              checked={profile.notificationsEnabled}
              onChange={() => setProfile((p) => ({ ...p, notificationsEnabled: !p.notificationsEnabled }))}
            />
            <ToggleRow
              label="Notifications email"
              description="Recevoir des emails sur la progression et les rappels."
              checked={profile.emailNotifications}
              onChange={() => setProfile((p) => ({ ...p, emailNotifications: !p.emailNotifications }))}
            />
          </Card>
        </div>

        <div className="space-y-6">
          <Card className="border-orange-100" id="appearance">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">Apparence</h2>
            <Button variant="secondary" className="rounded-full" onClick={toggleTheme}>
              {isDark ? 'Passer en theme clair' : 'Passer en theme sombre'}
            </Button>
            <div className="mt-4 rounded-2xl border p-4" style={{ background: previewColors.background, borderColor: previewColors.border }}>
              <p className="text-sm" style={{ color: previewColors.text }}>
                Apercu du theme actuel
              </p>
            </div>
          </Card>

          <Card className="border-slate-200" id="advanced">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">Parametres avances</h2>
            <p className="text-sm text-slate-600">Mode expert, options de test et personnalisation avancée.</p>
            <div className="mt-4">
              <Button variant="danger" className="rounded-full">Reinitialiser les preferences</Button>
            </div>
          </Card>

          <Button className="w-full justify-center rounded-full" onClick={saveProfile} disabled={saving}>
            {saving ? 'Enregistrement...' : 'Enregistrer les parametres'}
          </Button>
        </div>
      </div>
    </div>
  );
}

function ToggleRow({ label, description, checked, onChange }) {
  return (
    <div className="mb-3 flex items-center justify-between rounded-2xl border border-slate-100 p-3">
      <div className="pr-3">
        <p className="text-sm font-semibold text-slate-900">{label}</p>
        <p className="text-xs text-slate-500">{description}</p>
      </div>
      <button
        type="button"
        onClick={onChange}
        className={`relative h-6 w-11 rounded-full transition ${checked ? 'bg-emerald-500' : 'bg-slate-300'}`}
      >
        <span className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition ${checked ? 'left-5' : 'left-0.5'}`} />
      </button>
    </div>
  );
}
