from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .serializers import (
    LessonProgressSerializer,
    MasterySerializer,
    RecommendationSerializer,
    StudentMasterySerializer,
)
from .models import LessonProgress, Mastery, Recommendation, StudentMastery


class ProgressOverview(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        masteries = Mastery.objects.filter(user=user)
        adaptive_masteries = StudentMastery.objects.filter(user=user, lesson__isnull=True)
        recent = LessonProgress.objects.filter(user=user).order_by('-last_seen_at')[:10]
        return Response({
            'masteries': MasterySerializer(masteries, many=True).data,
            'adaptive_masteries': StudentMasterySerializer(adaptive_masteries, many=True).data,
            'recent_activity': LessonProgressSerializer(recent, many=True).data,
        })


class RecommendationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        recs = Recommendation.objects.filter(user=request.user).order_by('-priority', 'created_at')
        return Response(RecommendationSerializer(recs, many=True).data)


class MarkLessonComplete(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        lesson_id = request.data.get('lesson_id')
        pct = request.data.get('completion_pct')
        if not lesson_id:
            return Response({'detail': 'lesson_id requis'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            pct = float(pct)
        except Exception:
            pct = 100.0

        from content.models import Lesson
        try:
            lesson = Lesson.objects.get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response({'detail': 'lecon introuvable'}, status=status.HTTP_404_NOT_FOUND)

        obj, _ = LessonProgress.objects.update_or_create(user=request.user, lesson=lesson, defaults={'completion_pct': pct})
        return Response(LessonProgressSerializer(obj).data)
