import React from 'react';
import Card from '../components/ui/Card';
import BackButton from '../components/ui/BackButton';

export default function AccessDeniedPage() {
  return (
    <div className="py-16">
      <div className="mx-auto w-full max-w-2xl">
        <Card className="border-red-100 bg-gradient-to-br from-white via-red-50 to-orange-50">
          <div className="text-center">
            <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-red-100 text-2xl">
              !
            </div>
            <h1 className="text-3xl font-bold text-slate-900">Acces refuse</h1>
            <p className="mt-3 text-sm text-slate-600">Cette page est reservee aux administrateurs.</p>
            <div className="mt-6 flex justify-center">
              <BackButton to="/app" label="Retour au tableau de bord" />
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}
