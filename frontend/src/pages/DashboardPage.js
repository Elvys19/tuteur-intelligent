import React from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Alert from '../components/ui/Alert';

export default function DashboardPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const accessDeniedMessage = location?.state?.error || '';

  return (
    <div className="mx-auto w-full max-w-4xl space-y-5">
      {accessDeniedMessage ? <Alert type="error">{accessDeniedMessage}</Alert> : null}
      <Card className="rounded-3xl border border-emerald-100 bg-gradient-to-br from-emerald-50 via-sky-50 to-orange-50">
        <h1 className="mt-2 text-3xl font-black text-slate-900 sm:text-4xl">Pret a apprendre ?</h1>
        <p className="mt-2 text-base text-slate-700">Appuie sur le bouton pour continuer.</p>
        <div className="mt-5">
          <Button size="xl" className="w-full justify-center sm:w-auto" onClick={() => navigate('/levels')}>
            Continuer / S'entrainer
          </Button>
        </div>
      </Card>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <Card className="rounded-3xl hoverable">
          <div className="text-4xl" aria-hidden>
            📚
          </div>
          <h2 className="mt-2 text-2xl font-bold">Parcours</h2>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">Niveaux -> Matieres -> Lecons</p>
          <div className="mt-4">
            <Button size="xl" variant="secondary" className="w-full justify-center" onClick={() => navigate('/levels')}>
              Ouvrir
            </Button>
          </div>
        </Card>

        <Card className="rounded-3xl hoverable">
          <div className="text-4xl" aria-hidden>
            📈
          </div>
          <h2 className="mt-2 text-2xl font-bold">Progression</h2>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">Vois tes resultats simplement.</p>
          <div className="mt-4">
            <Button size="xl" variant="secondary" className="w-full justify-center" onClick={() => navigate('/progress')}>
              Voir
            </Button>
          </div>
        </Card>
      </div>

      <Card className="rounded-3xl">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-2xl font-bold">Mon profil</h2>
            <p className="text-sm text-slate-600 dark:text-slate-300">Modifier mes informations.</p>
          </div>
          <Button size="xl" className="w-full justify-center sm:w-auto" onClick={() => navigate('/profile')}>
            Profil
          </Button>
        </div>
      </Card>
    </div>
  );
}
