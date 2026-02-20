from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from .models import Level, Subject, Lesson
from .serializers import LevelSerializer, SubjectSerializer, LessonSerializer


class LevelViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LevelSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Level.objects.all().order_by('order', 'id')
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(category=category)
        return qs


class SubjectViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SubjectSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Subject.objects.all().order_by("id")
        level_id = self.request.query_params.get("level_id")
        if level_id:
            qs = qs.filter(level_id=level_id)
        return qs


class LessonViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LessonSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Lesson.objects.all().order_by("-created_at", "id")
        subject_id = self.request.query_params.get("subject_id")
        if subject_id:
            qs = qs.filter(subject_id=subject_id)
        return qs
