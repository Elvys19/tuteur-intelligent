import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import StatCard from '../components/ui/StatCard';
import Input from '../components/ui/Input';

export default function UserProfilePage() {
  const { user, refreshAuth } = useAuth();
  const [profile, setProfile] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      setLoading(true);
      const response = await api.get('/user/profile/');
      setProfile(response.data);
    } catch (err) {
      setError('Erreur lors du chargement du profil');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveProfile = async () => {
    try {
      setSaving(true);
      await api.put('/user/profile/', profile);
      await refreshAuth();
      setIsEditing(false);
      setError(null);
    } catch (err) {
      setError('Erreur lors de la sauvegarde du profil');
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <p>Chargement...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-slate-900 dark:to-slate-800 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto space-y-6">
        {/* Header */}
        <div className="space-y-2">
          <h1 className="text-3xl sm:text-4xl font-bold text-slate-900 dark:text-white">Mon Profil</h1>
          <p className="text-gray-600 dark:text-gray-400">Gérez vos informations personnelles et préférences</p>
        </div>

        {error && (
          <div className="bg-red-50 dark:bg-red-900 border border-red-200 dark:border-red-700 rounded-2xl p-4 text-red-800 dark:text-red-200">
            {error}
          </div>
        )}

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <StatCard icon="⭐" label="XP Total" value={user?.xp || 0} color="orange" />
          <StatCard icon="🔥" label="Streak" value={user?.streak || 0} subValue="jours" color="emerald" />
          <StatCard icon="🏆" label="Badges" value={user?.badges?.length || 0} color="blue" />
          <StatCard icon="📚" label="Matières" value={user?.masteries?.length || 0} color="purple" />
        </div>

        {/* Profile Information */}
        <Card header="Informations Personnelles" variant="gradient">
          <div className="space-y-5">
            {isEditing ? (
              <>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <Input
                    label="Nom complet"
                    value={profile?.full_name || ''}
                    onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
                  />
                  <Input
                    label="Email"
                    value={user?.email || ''}
                    disabled
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-900 dark:text-white mb-2">Bio</label>
                  <textarea
                    className="w-full rounded-2xl border border-gray-200 dark:border-slate-700 bg-white dark:bg-slate-800 px-4 py-3 text-sm dark:text-white focus:outline-none focus:ring-4 focus:ring-emerald-300"
                    rows="4"
                    value={profile?.bio || ''}
                    onChange={(e) => setProfile({ ...profile, bio: e.target.value })}
                  />
                </div>
              </>
            ) : (
              <div className="space-y-4">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Nom complet</p>
                  <p className="text-lg font-semibold text-slate-900 dark:text-white">
                    {profile?.full_name || 'Non renseigné'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Email</p>
                  <p className="text-lg font-semibold text-slate-900 dark:text-white">{user?.email}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Bio</p>
                  <p className="text-lg text-slate-900 dark:text-white">{profile?.bio || 'Aucune bio'}</p>
                </div>
              </div>
            )}

            <div className="pt-4 border-t border-gray-200 dark:border-slate-700">
              {isEditing ? (
                <div className="flex gap-3">
                  <Button variant="primary" size="lg" onClick={handleSaveProfile} isLoading={saving}>
                    Enregistrer
                  </Button>
                  <Button variant="ghost" size="lg" onClick={() => setIsEditing(false)}>
                    Annuler
                  </Button>
                </div>
              ) : (
                <Button variant="primary" size="lg" onClick={() => setIsEditing(true)}>
                  Modifier le profil
                </Button>
              )}
            </div>
          </div>
        </Card>

        {/* Badges */}
        {user?.badges && user.badges.length > 0 && (
          <Card header="Mes Badges">
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
              {user.badges.map((badge) => (
                <div key={badge.name} className="flex flex-col items-center gap-2 p-4 text-center rounded-2xl bg-yellow-50 dark:bg-yellow-900">
                  <div className="text-4xl">{badge.icon || '🏆'}</div>
                  <p className="font-medium text-sm text-slate-900 dark:text-white">{badge.name}</p>
                  <p className="text-xs text-gray-600 dark:text-gray-300">{badge.description}</p>
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Subject Masteries */}
        {user?.masteries && user.masteries.length > 0 && (
          <Card header="Maîtrise par Matière">
            <div className="space-y-3">
              {user.masteries.map((mastery) => (
                <div key={mastery.subject} className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="font-medium text-slate-900 dark:text-white">{mastery.subject}</span>
                    <span className="text-sm font-semibold text-emerald-600 dark:text-emerald-400">
                      {mastery.mastery_score}%
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 dark:bg-slate-700 rounded-full h-3">
                    <div
                      className="bg-gradient-to-r from-emerald-500 to-emerald-600 h-3 rounded-full transition-all"
                      style={{ width: `${mastery.mastery_score}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}
