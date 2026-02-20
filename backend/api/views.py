from django.http import JsonResponse
import logging

from django.db.models import Max
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import UserProfile
from .serializers import UserProfileSerializer
from .auth_views import ensure_user_profile

logger = logging.getLogger(__name__)


def health(request):
    return JsonResponse({"ok": True})


@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    """Get or update user profile without raw 500 errors."""
    try:
        user = request.user
        if not user or not user.is_authenticated:
            return Response(
                {'detail': 'Authentification requise.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        profile = ensure_user_profile(user)

        if request.method == 'GET':
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data, status=status.HTTP_200_OK)

        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Exception:
        logger.exception("user_profile_failed")
        return Response(
            {'detail': 'Erreur interne lors de la recuperation du profil utilisateur.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


class StudentDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        today = timezone.localdate()

        payload = {
            "goal": {"target": 5, "done_today": 0},
            "streak": {"days": 0, "label": "Continue tes efforts"},
            "mastery": [],
            "recent_activity": [],
            "recommendations": {"lessons": [], "exercises": []},
            "gamification": {"xp": 0, "badges": [], "level": 0},
        }

        try:
            from assessment.models import Submission

            payload["goal"]["done_today"] = Submission.objects.filter(user=user, created_at__date=today).count()
        except Exception:
            logger.exception("student_dashboard: submissions unavailable")

        streak_days = 0
        try:
            from gamification.models import GamificationProfile, UserBadge

            profile, _ = GamificationProfile.objects.get_or_create(user=user)
            streak_days = int(profile.streak_days or 0)
            badges = (
                UserBadge.objects.filter(user=user)
                .select_related("badge")
                .order_by("-awarded_at")[:6]
            )
            payload["gamification"] = {
                "xp": int(profile.xp_total or 0),
                "badges": [{"name": row.badge.name, "icon": row.badge.icon or ""} for row in badges],
                "level": max(1, int((profile.xp_total or 0) // 100) + 1),
            }
        except Exception:
            logger.exception("student_dashboard: gamification unavailable")

        mastery_rows = []
        try:
            from mastery.models import MasteryScore

            mastery_rows = list(
                MasteryScore.objects.select_related("subject")
                .filter(user=user)
                .order_by("subject__name")
                .values("subject_id", "subject__name", "mastery_score")
            )
        except Exception:
            try:
                from progress.models import Mastery

                mastery_rows = list(
                    Mastery.objects.select_related("subject")
                    .filter(user=user)
                    .order_by("subject__name")
                    .values("subject_id", "subject__name", "mastery_score")
                )
            except Exception:
                logger.exception("student_dashboard: mastery unavailable")

        mastery_payload = []
        for row in mastery_rows:
            score = float(row.get("mastery_score") or 0.0)
            if score < 40:
                status_label = "faible"
            elif score < 70:
                status_label = "moyen"
            else:
                status_label = "bon"
            mastery_payload.append(
                {
                    "subject_id": row.get("subject_id"),
                    "subject_name": row.get("subject__name") or "",
                    "score": round(score, 2),
                    "status": status_label,
                }
            )
        payload["mastery"] = mastery_payload

        if streak_days <= 0:
            streak_days = 0
        payload["streak"]["days"] = streak_days
        payload["streak"]["label"] = (
            "Serie excellente" if streak_days >= 7 else "Bonne dynamique" if streak_days >= 3 else "Continue tes efforts"
        )

        try:
            from progress.models import LessonProgress

            recent = (
                LessonProgress.objects.select_related("lesson")
                .filter(user=user)
                .order_by("-last_seen_at")[:5]
            )
            payload["recent_activity"] = [
                {
                    "lesson_id": row.lesson_id,
                    "lesson_title": row.lesson.title,
                    "seen_at": row.last_seen_at,
                    "completion_pct": int(round(float(row.completion_pct or 0))),
                }
                for row in recent
            ]
        except Exception:
            try:
                from assessment.models import Submission

                fallback = (
                    Submission.objects.select_related("exercise__lesson")
                    .filter(user=user)
                    .values("exercise__lesson_id", "exercise__lesson__title")
                    .annotate(seen_at=Max("created_at"))
                    .order_by("-seen_at")[:5]
                )
                payload["recent_activity"] = [
                    {
                        "lesson_id": row["exercise__lesson_id"],
                        "lesson_title": row["exercise__lesson__title"],
                        "seen_at": row["seen_at"],
                        "completion_pct": 0,
                    }
                    for row in fallback
                ]
            except Exception:
                logger.exception("student_dashboard: recent_activity unavailable")

        try:
            from progress.models import Recommendation

            lessons = (
                Recommendation.objects.select_related("lesson")
                .filter(user=user)
                .order_by("-priority", "-created_at")[:5]
            )
            payload["recommendations"]["lessons"] = [
                {
                    "lesson_id": row.lesson_id,
                    "lesson_title": row.lesson.title,
                    "reason": row.reason,
                    "priority": int(row.priority or 0),
                }
                for row in lessons
            ]
        except Exception:
            logger.exception("student_dashboard: lesson recommendations unavailable")

        try:
            from mastery.api_views import RevisionTodayView

            revision_response = RevisionTodayView().get(request)
            revision_data = getattr(revision_response, "data", {}) or {}
            exercises = revision_data.get("exercises") or []
            payload["recommendations"]["exercises"] = [
                {
                    "exercise_id": item.get("id"),
                    "question": item.get("question") or "",
                    "lesson_id": item.get("lesson_id"),
                    "lesson_title": item.get("lesson_title") or "",
                    "reason": "Exercice recommande pour renforcer ta maitrise.",
                }
                for item in exercises[:5]
            ]
            if not payload["recommendations"]["lessons"]:
                payload["recommendations"]["lessons"] = [
                    {
                        "lesson_id": item.get("id"),
                        "lesson_title": item.get("title") or "",
                        "reason": "Lecon a reviser aujourd'hui.",
                        "priority": 80,
                    }
                    for item in (revision_data.get("lessons") or [])[:5]
                ]
        except Exception:
            logger.exception("student_dashboard: revision recommendations unavailable")

        return Response(payload)

