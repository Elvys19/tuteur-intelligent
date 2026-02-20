from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Level, Subject, Lesson
from .serializers import LevelSerializer, SubjectSerializer, LessonSerializer
from api.permissions import IsAuthenticatedReadOnlyOrAdminWrite


class LevelViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Level.objects.all().order_by('order')
    serializer_class = LevelSerializer
    permission_classes = [IsAuthenticated]


class SubjectViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SubjectSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Subject.objects.select_related('level').all().order_by('level__order', 'name')
        level_id = self.request.query_params.get('level_id')
        if level_id:
            qs = qs.filter(level_id=level_id)
        return qs


class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.select_related('subject__level').all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticatedReadOnlyOrAdminWrite]

    def get_queryset(self):
        qs = Lesson.objects.select_related('subject__level').all().order_by('subject__level__order', 'order_index', '-created_at')
        subject_id = self.request.query_params.get('subject_id')
        level_id = self.request.query_params.get('level_id')
        subject_name = self.request.query_params.get('subject_name')
        if subject_id:
            qs = qs.filter(subject_id=subject_id)
        if level_id:
            qs = qs.filter(subject__level_id=level_id)
        if subject_name:
            qs = qs.filter(subject__name__iexact=subject_name)
        return qs

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['include_exercises'] = self.action == 'retrieve'
        return context
