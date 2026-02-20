from django.db.models import Value
from django.db.models.functions import Coalesce
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from assessment.models import Exercise, Submission
from content.models import Lesson
from .models import MasteryScore, ReviewItem


class RevisionTodayView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = timezone.now()
        due_items = (
            ReviewItem.objects.select_related("lesson__subject__level")
            .filter(user=request.user, next_review_at__lte=now)
            .order_by("next_review_at")[:2]
        )

        lessons = [
            {
                "id": item.lesson.id,
                "title": item.lesson.title,
                "subject_id": item.lesson.subject_id,
                "subject_name": item.lesson.subject.name,
                "level_name": item.lesson.subject.level.name,
                "next_review_at": item.next_review_at,
                "interval_days": item.interval_days,
            }
            for item in due_items
        ]

        lesson_ids = [l["id"] for l in lessons]
        subject_mastery = {
            row["subject_id"]: row["mastery_score"]
            for row in MasteryScore.objects.filter(user=request.user).values("subject_id", "mastery_score")
        }

        exercises = []
        if lesson_ids:
            exercise_qs = (
                Exercise.objects.select_related("lesson__subject")
                .filter(lesson_id__in=lesson_ids)
                .annotate(_difficulty=Coalesce("difficulty", Value(0)))
                .order_by("-_difficulty", "id")
            )
            ranked = sorted(
                list(exercise_qs),
                key=lambda ex: (
                    subject_mastery.get(ex.lesson.subject_id, 50.0),
                    -int(ex.difficulty or 0),
                    ex.id,
                ),
            )
            for ex in ranked[:5]:
                exercises.append(
                    {
                        "id": ex.id,
                        "lesson_id": ex.lesson_id,
                        "lesson_title": ex.lesson.title,
                        "question": ex.question,
                        "type": ex.type,
                        "difficulty": ex.difficulty,
                        "subject_id": ex.lesson.subject_id,
                        "subject_name": ex.lesson.subject.name,
                    }
                )

        today = timezone.localdate()
        done = Submission.objects.filter(user=request.user, created_at__date=today).count()

        return Response(
            {
                "lessons": lessons,
                "exercises": exercises,
                "goal": {"target": 5, "done": done},
            }
        )


class MasteryMeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        rows = (
            MasteryScore.objects.select_related("subject__level")
            .filter(user=request.user)
            .order_by("subject__level__order", "subject__name")
        )
        data = [
            {
                "subject_id": row.subject_id,
                "subject_name": row.subject.name,
                "level_name": row.subject.level.name,
                "mastery_score": row.mastery_score,
                "streak_correct": row.streak_correct,
                "streak_wrong": row.streak_wrong,
                "last_result": row.last_result,
                "updated_at": row.updated_at,
            }
            for row in rows
        ]
        return Response({"mastery": data})
