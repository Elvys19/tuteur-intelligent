from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from assessment.models import Exercise, Submission
from assessment.serializers import ExercisePublicSerializer
from content.models import Lesson

from .models import AdaptiveProfile


def _consecutive_tail_count(values, expected):
    count = 0
    for value in reversed(values):
        if bool(value) == expected:
            count += 1
        else:
            break
    return count


class AdaptiveNextExercisesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile, _ = AdaptiveProfile.objects.get_or_create(user=request.user)
        subject_id = request.query_params.get("subject_id")

        if not subject_id:
            latest_submission = (
                Submission.objects.select_related("exercise__lesson__subject")
                .filter(user=request.user)
                .order_by("-created_at")
                .first()
            )
            if latest_submission:
                subject_id = latest_submission.exercise.lesson.subject_id

        queryset = Exercise.objects.select_related("lesson__subject")
        if subject_id:
            queryset = queryset.filter(lesson__subject_id=subject_id)
        queryset = queryset.filter(difficulty=profile.current_difficulty).order_by("id")
        exercises = queryset[:5]

        return Response(
            {
                "current_difficulty": profile.current_difficulty,
                "accuracy_rate": profile.accuracy_rate,
                "subject_id": int(subject_id) if subject_id else None,
                "exercises": ExercisePublicSerializer(exercises, many=True).data,
            }
        )


class AdaptiveRecommendationView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile, _ = AdaptiveProfile.objects.get_or_create(user=request.user)
        results = list(profile.last_5_results or [])

        wrong_streak = _consecutive_tail_count(results, expected=False)
        correct_streak = _consecutive_tail_count(results, expected=True)

        latest_submission = (
            Submission.objects.select_related("exercise__lesson__subject")
            .filter(user=request.user)
            .order_by("-created_at")
            .first()
        )
        latest_lesson = latest_submission.exercise.lesson if latest_submission else None
        latest_subject = latest_lesson.subject if latest_lesson else None

        response = {
            "message": "Continue comme ca. Prends ton temps et lis bien chaque question.",
            "suggested_lesson_id": None,
            "suggested_subject_id": latest_subject.id if latest_subject else None,
        }

        if wrong_streak >= 3:
            response["message"] = "Tu as besoin de revision. Revois une lecon avant de continuer les exercices."
            if latest_lesson:
                response["suggested_lesson_id"] = latest_lesson.id
                response["suggested_subject_id"] = latest_lesson.subject_id
            return Response(response)

        if profile.accuracy_rate < 50:
            response["message"] = "Ta precision est encore faible. Reprends une lecon simple pour consolider."
            if latest_lesson:
                response["suggested_lesson_id"] = latest_lesson.id
                response["suggested_subject_id"] = latest_lesson.subject_id
            else:
                lesson = Lesson.objects.select_related("subject").order_by("id").first()
                if lesson:
                    response["suggested_lesson_id"] = lesson.id
                    response["suggested_subject_id"] = lesson.subject_id
            return Response(response)

        if correct_streak >= 5:
            response["message"] = "Excellent travail. Tu peux tenter des exercices plus difficiles."
            if latest_subject:
                response["suggested_subject_id"] = latest_subject.id
            return Response(response)

        return Response(response)
