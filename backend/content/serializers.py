from rest_framework import serializers
from .models import Level, Subject, Lesson


def subject_display_name(name: str) -> str:
    value = str(name or '').strip()
    if value == 'PC':
        return 'Physique-Chimie'
    return value


class LevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Level
        fields = ('id', 'name', 'order', 'category')


class SubjectSerializer(serializers.ModelSerializer):
    level = serializers.PrimaryKeyRelatedField(queryset=Level.objects.all())
    level_name = serializers.CharField(source='level.name', read_only=True)
    display_name = serializers.SerializerMethodField()

    class Meta:
        model = Subject
        fields = ('id', 'name', 'display_name', 'level', 'level_name')

    def get_display_name(self, obj):
        return subject_display_name(obj.name)


class LessonSerializer(serializers.ModelSerializer):
    subject = serializers.PrimaryKeyRelatedField(queryset=Subject.objects.all())
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    subject_display_name = serializers.SerializerMethodField()
    level_id = serializers.IntegerField(source='subject.level.id', read_only=True)
    level_name = serializers.CharField(source='subject.level.name', read_only=True)
    exercises = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = (
            'id',
            'title',
            'description',
            'summary',
            'order_index',
            'estimated_duration_minutes',
            'objectives_json',
            'content',
            'visual_assets_json',
            'subject',
            'subject_name',
            'subject_display_name',
            'level_id',
            'level_name',
            'exercises',
            'created_at',
        )

    def get_subject_display_name(self, obj):
        return subject_display_name(obj.subject.name)

    def get_exercises(self, obj):
        include_exercises = bool(self.context.get('include_exercises'))
        if not include_exercises:
            return []
        from assessment.models import Exercise
        from assessment.serializers import ExercisePublicSerializer

        rows = Exercise.objects.filter(lesson=obj).order_by('difficulty', 'id')
        return ExercisePublicSerializer(rows, many=True).data
