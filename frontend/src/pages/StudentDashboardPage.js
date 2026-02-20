import React, { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Badge from "../components/ui/Badge";
import Alert from "../components/ui/Alert";
import Spinner from "../components/ui/Spinner";
import EmptyState from "../components/ui/EmptyState";

function statusVariant(status) {
  if (status === "bon") return "success";
  if (status === "moyen") return "info";
  return "danger";
}

export default function StudentDashboardPage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [data, setData] = useState(null);

  const loadDashboard = () => {
    setLoading(true);
    setError("");
    api
      .get("/student/dashboard/")
      .then((res) => setData(res.data || null))
      .catch((err) => {
        if (err.response?.status === 401) {
          navigate("/login", { replace: true });
          return;
        }
        setError(err.response?.data?.detail || "Erreur de chargement du tableau de progression.");
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  const mastery = data?.mastery || [];
  const lowMastery = mastery.filter((item) => item.status === "faible");
  const goal = data?.goal || { target: 5, done_today: 0 };
  const pct = Math.min(100, Math.round(((goal.done_today || 0) / Math.max(goal.target || 1, 1)) * 100));
  const hasGamificationCard =
    (data?.gamification?.xp || 0) > 0 ||
    (data?.gamification?.level || 0) > 0 ||
    (data?.gamification?.badges || []).length > 0;

  const planMessage = useMemo(() => {
    if (lowMastery.length) {
      return `Aujourd'hui, revise ${lowMastery[0].subject_name} + fais 3 exercices.`;
    }
    return "Aujourd'hui, continue avec une nouvelle lecon !";
  }, [lowMastery]);

  if (loading) {
    return (
      <div className="py-12 text-center">
        <Spinner />
      </div>
    );
  }

  if (error) return <Alert type="error">{error}</Alert>;

  const isEmpty =
    !mastery.length &&
    !(data?.recent_activity || []).length &&
    !(data?.recommendations?.lessons || []).length &&
    !(data?.recommendations?.exercises || []).length;

  if (isEmpty) {
    return (
      <EmptyState
        title="Aucun progres pour le moment"
        description="Commence une lecon pour voir ton progres ici."
      />
    );
  }

  return (
    <div className="space-y-4">
      <Card className="border-emerald-100 bg-gradient-to-br from-emerald-50 via-cyan-50 to-yellow-50">
        <div className="flex items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">📊 Mon progres</h1>
            <p className="mt-1 text-sm text-slate-600">Chaque jour un pas de plus 💪</p>
            <p className="mt-2 text-sm text-slate-700">{planMessage}</p>
          </div>
          <Button size="sm" variant="secondary" onClick={loadDashboard}>
            Refresh
          </Button>
        </div>
      </Card>

      {goal.done_today >= goal.target && (
        <Alert type="success">🎉 Bravo ! Objectif du jour atteint.</Alert>
      )}

      <div className={`grid grid-cols-1 gap-4 ${hasGamificationCard ? "md:grid-cols-3" : "md:grid-cols-2"}`}>
        <Card className="border-blue-100">
          <p className="text-sm text-slate-500">Objectif du jour</p>
          <p className="mt-1 text-2xl font-bold text-blue-600">
            {goal.done_today}/{goal.target}
          </p>
          <div className="mt-3 h-3 overflow-hidden rounded-full bg-slate-100">
            <div className="h-3 rounded-full bg-blue-500" style={{ width: `${pct}%` }} />
          </div>
        </Card>

        <Card className="border-orange-100">
          <p className="text-sm text-slate-500">Serie</p>
          <p className="mt-1 text-2xl font-bold text-orange-500">{data?.streak?.days || 0} jours</p>
          <p className="mt-1 text-xs text-slate-500">{data?.streak?.label || "Continue tes efforts"}</p>
        </Card>

        {hasGamificationCard && (
          <Card className="border-emerald-100">
            <p className="text-sm text-slate-500">XP / Niveau</p>
            <p className="mt-1 text-2xl font-bold text-emerald-600">
              {data?.gamification?.xp || 0} XP
            </p>
            <p className="mt-1 text-xs text-slate-500">Niveau {data?.gamification?.level || 1}</p>
          </Card>
        )}
      </div>

      <Card className="border-slate-100">
        <h2 className="text-xl font-semibold text-slate-900">Maitrise par matiere</h2>
        <div className="mt-3 space-y-3">
          {mastery.map((item) => (
            <div key={item.subject_id} className="rounded-2xl border border-slate-100 bg-white p-3">
              <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                  <p className="font-semibold text-slate-900">{item.subject_name}</p>
                  <Badge variant={statusVariant(item.status)}>{item.status}</Badge>
                </div>
                {item.status === "faible" && (
                  <Button size="sm" variant="secondary" onClick={() => navigate("/revision")}>
                    Reviser
                  </Button>
                )}
              </div>
              <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-100">
                <div className="h-2 rounded-full bg-emerald-500" style={{ width: `${Math.max(0, Math.min(100, item.score || 0))}%` }} />
              </div>
            </div>
          ))}
          {!mastery.length && <p className="text-sm text-slate-500">Aucune donnee de maitrise.</p>}
        </div>
      </Card>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card className="border-indigo-100">
          <h2 className="text-xl font-semibold text-slate-900">Recommandations lecons</h2>
          <div className="mt-3 space-y-2">
            {(data?.recommendations?.lessons || []).map((item) => (
              <div key={item.lesson_id} className="rounded-2xl border border-slate-100 bg-white p-3">
                <p className="font-semibold text-slate-900">{item.lesson_title}</p>
                <p className="mt-1 text-xs text-slate-500">{item.reason}</p>
                <div className="mt-2">
                  <Button size="sm" onClick={() => navigate(`/lesson/${item.lesson_id}`)}>
                    Ouvrir la lecon
                  </Button>
                </div>
              </div>
            ))}
            {!(data?.recommendations?.lessons || []).length && (
              <p className="text-sm text-slate-500">Aucune lecon recommandee pour le moment.</p>
            )}
          </div>
        </Card>

        <Card className="border-emerald-100">
          <h2 className="text-xl font-semibold text-slate-900">Recommandations exercices</h2>
          <div className="mt-3 space-y-2">
            {(data?.recommendations?.exercises || []).map((item) => (
              <div key={item.exercise_id} className="rounded-2xl border border-slate-100 bg-white p-3">
                <p className="font-semibold text-slate-900">{item.question}</p>
                <p className="mt-1 text-xs text-slate-500">{item.reason}</p>
                <div className="mt-2">
                  <Button size="sm" variant="secondary" onClick={() => navigate(`/exercises/${item.lesson_id}`)}>
                    S'entrainer
                  </Button>
                </div>
              </div>
            ))}
            {!(data?.recommendations?.exercises || []).length && (
              <p className="text-sm text-slate-500">Aucun exercice recommande pour le moment.</p>
            )}
          </div>
        </Card>
      </div>

      <Card className="border-orange-100">
        <h2 className="text-xl font-semibold text-slate-900">Activite recente</h2>
        <div className="mt-3 space-y-2">
          {(data?.recent_activity || []).map((item, idx) => (
            <div key={`${item.lesson_id}-${idx}`} className="rounded-2xl border border-slate-100 bg-white p-3">
              <p className="font-semibold text-slate-900">{item.lesson_title}</p>
              <p className="text-xs text-slate-500">
                {item.seen_at ? new Date(item.seen_at).toLocaleString() : "-"} • Completion {item.completion_pct || 0}%
              </p>
            </div>
          ))}
          {!(data?.recent_activity || []).length && (
            <p className="text-sm text-slate-500">Aucune activite recente.</p>
          )}
        </div>
      </Card>
    </div>
  );
}
