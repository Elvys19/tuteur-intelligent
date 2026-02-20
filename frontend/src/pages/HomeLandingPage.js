import React from 'react';
import { useNavigate } from 'react-router-dom';
import { getAccess } from '../services/api';
import Button from '../components/ui/Button';

export default function HomeLandingPage() {
  const authed = !!getAccess();
  const navigate = useNavigate();

  return (
    <div className="bg-gradient-to-b from-emerald-50 via-sky-50/50 to-white py-8 sm:py-12 scroll-smooth">
      <section className="mx-auto max-w-6xl px-4">
        <div className="relative overflow-hidden rounded-3xl border border-emerald-100 bg-gradient-to-br from-emerald-100/70 via-white to-sky-100/70 p-6 shadow-lg sm:p-8 lg:p-12">
          <div className="pointer-events-none absolute -right-12 -top-12 h-44 w-44 rounded-full bg-emerald-200/40 blur-2xl" />
          <div className="pointer-events-none absolute -bottom-10 -left-10 h-44 w-44 rounded-full bg-sky-200/40 blur-2xl" />
          <div className="relative grid grid-cols-1 items-center gap-8 lg:grid-cols-2">
            <div>
              <p className="mb-4 inline-flex rounded-full border border-emerald-200 bg-white px-3 py-1 text-xs font-bold uppercase tracking-wide text-emerald-700">
                Tuteur intelligent
              </p>
              <h1 className="text-3xl font-black leading-tight text-slate-900 sm:text-4xl lg:text-5xl">
                Apprends plus vite avec ton tuteur intelligent
              </h1>
              <p className="mt-4 max-w-xl text-base leading-relaxed text-slate-600 sm:text-lg">
                Des lecons simples, des exercices interactifs et une IA qui t explique.
              </p>
              <div className="mt-7 flex flex-col gap-3 sm:flex-row sm:items-center">
                {!authed ? (
                  <>
                    <Button
                      size="lg"
                      onClick={() => navigate('/register')}
                      className="w-full rounded-2xl bg-emerald-600 px-6 hover:bg-emerald-700 focus-visible:ring-4 focus-visible:ring-emerald-200 sm:w-auto transition-all duration-300"
                      aria-label="Commencer maintenant"
                    >
                      Commencer maintenant
                    </Button>
                    <Button
                      variant="outline"
                      size="lg"
                      onClick={() => navigate('/login')}
                      className="w-full rounded-2xl px-6 sm:w-auto transition-all duration-300"
                      aria-label="Se connecter"
                    >
                      Se connecter
                    </Button>
                  </>
                ) : (
                  <Button
                    size="lg"
                    onClick={() => navigate('/app')}
                    className="w-full rounded-2xl bg-emerald-600 px-6 hover:bg-emerald-700 sm:w-auto transition-all duration-300"
                    aria-label="Commencer maintenant"
                  >
                    Commencer maintenant
                  </Button>
                )}
              </div>
            </div>
            <div className="flex items-center justify-center">
              <div className="w-full max-w-sm rounded-3xl border border-white/70 bg-white/90 p-6 text-center shadow-md transition-all duration-300 hover:scale-[1.02]">
                <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-amber-100 text-3xl">
                  🎓
                </div>
                <h2 className="text-xl font-bold text-slate-900">Ton espace d apprentissage</h2>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">
                  Lis, pratique et progresse chaque jour avec des activites adaptees a ton niveau.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto mt-10 max-w-6xl px-4 sm:mt-14">
        <div className="mb-6 text-center">
          <h2 className="text-2xl font-extrabold text-slate-900 sm:text-3xl">Fonctionnalites principales</h2>
          <p className="mt-2 text-sm text-slate-600 sm:text-base">Tout ce qu il faut pour apprendre avec confiance.</p>
        </div>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <div className="rounded-3xl border border-emerald-100 bg-white p-5 shadow-sm transition-all duration-300 hover:scale-[1.02] hover:shadow-md">
            <div className="mb-3 inline-flex h-12 w-12 items-center justify-center rounded-xl bg-emerald-100 text-2xl">📚</div>
            <h3 className="text-lg font-bold text-slate-900">Lecons simples</h3>
            <p className="mt-2 text-sm text-slate-600">Des explications faciles adaptees au niveau de chaque eleve.</p>
          </div>
          <div className="rounded-3xl border border-sky-100 bg-white p-5 shadow-sm transition-all duration-300 hover:scale-[1.02] hover:shadow-md">
            <div className="mb-3 inline-flex h-12 w-12 items-center justify-center rounded-xl bg-sky-100 text-2xl">🧠</div>
            <h3 className="text-lg font-bold text-slate-900">Exercices intelligents</h3>
            <p className="mt-2 text-sm text-slate-600">Questions progressives avec correction pour mieux comprendre.</p>
          </div>
          <div className="rounded-3xl border border-amber-100 bg-white p-5 shadow-sm transition-all duration-300 hover:scale-[1.02] hover:shadow-md">
            <div className="mb-3 inline-flex h-12 w-12 items-center justify-center rounded-xl bg-amber-100 text-2xl">🤖</div>
            <h3 className="text-lg font-bold text-slate-900">Assistant IA</h3>
            <p className="mt-2 text-sm text-slate-600">Pose tes questions et reçois une explication claire rapidement.</p>
          </div>
        </div>
      </section>

      <section className="mx-auto mt-10 max-w-6xl px-4 sm:mt-14">
        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm sm:p-8">
          <h2 className="text-center text-2xl font-extrabold text-slate-900 sm:text-3xl">Comment ca marche</h2>
          <div className="mt-8 grid grid-cols-1 gap-4 md:grid-cols-4">
            {[
              { n: '1', t: 'Choisis ta classe' },
              { n: '2', t: 'Lis la lecon' },
              { n: '3', t: 'Fais les exercices' },
              { n: '4', t: 'Obtiens ton score' },
            ].map((step, idx) => (
              <div key={step.n} className="relative rounded-2xl border border-slate-100 bg-slate-50 p-4 text-center transition-all duration-300 hover:-translate-y-0.5 hover:bg-white">
                <div className="mx-auto mb-3 flex h-10 w-10 items-center justify-center rounded-full bg-emerald-600 text-sm font-bold text-white">
                  {step.n}
                </div>
                <p className="text-sm font-semibold text-slate-800">{step.t}</p>
                {idx < 3 && (
                  <div className="absolute right-[-14px] top-1/2 hidden h-[2px] w-7 -translate-y-1/2 bg-emerald-300 md:block" />
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto mt-10 max-w-4xl px-4 pb-2 text-center sm:mt-14">
        <div className="rounded-3xl border border-emerald-100 bg-gradient-to-r from-emerald-100/60 to-sky-100/60 p-6 shadow-sm sm:p-8">
          <h2 className="text-2xl font-black text-slate-900 sm:text-3xl">Pret a apprendre ?</h2>
          <p className="mt-2 text-sm text-slate-600 sm:text-base">Commence ton parcours et progresse chaque jour.</p>
          <div className="mt-5">
            <Button
              size="lg"
              onClick={() => navigate(authed ? '/app' : '/register')}
              className="w-full rounded-2xl bg-emerald-600 px-8 hover:bg-emerald-700 sm:w-auto transition-all duration-300"
              aria-label="Commencer maintenant"
            >
              Commencer maintenant
            </Button>
          </div>
        </div>
      </section>
    </div>
  );
}
