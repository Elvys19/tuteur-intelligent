import React, { useEffect, useState } from 'react';
import api from '../services/api';
import Card from '../components/ui/Card';
import Spinner from '../components/ui/Spinner';
import EmptyState from '../components/ui/EmptyState';

export default function BadgesPage() {
  const [gami, setGami] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .get('/gamification/me/')
      .then((res) => setGami(res.data))
      .catch(() => setGami(null))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-center py-12"><Spinner /></div>;

  const badges = gami?.badges || [];

  return (
    <div>
      <h2 className="text-2xl font-semibold mb-4">Mes badges</h2>

      {badges.length === 0 ? (
        <EmptyState title="Aucun badge pour le moment" description="Gagnez des badges en completant des exercices et en gardant votre serie." />
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {badges.map((b) => (
            <Card key={b.name} className="p-4 flex items-start gap-3">
              <div className="text-4xl">{b.icon || '🏅'}</div>
              <div>
                <div className="font-semibold">{b.name}</div>
                <div className="text-sm text-gray-500">{b.description}</div>
                <div className="text-xs text-gray-400 mt-2">
                  Attribue le {b.awarded_at ? new Date(b.awarded_at).toLocaleString() : '-'}
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
