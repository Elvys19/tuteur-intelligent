from rest_framework import serializers
from .models import AdaptiveRecommendation, LessonProgress, Mastery, Recommendation, StudentMastery


class LessonProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonProgress
        fields = ('id', 'lesson', 'completion_pct', 'last_seen_at')


class MasterySerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)

    class Meta:
        model = Mastery
        fields = ('id', 'subject', 'subject_name', 'mastery_score', 'updated_at')


class RecommendationSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)

    class Meta:
        model = Recommendation
        fields = ('id', 'lesson', 'lesson_title', 'reason', 'priority', 'created_at')


class StudentMasterySerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)

    class Meta:
        model = StudentMastery
        fields = (
            'id',
            'subject',
            'subject_name',
            'lesson',
            'lesson_title',
            'mastery_score',
            'difficulty_hint',
            'last_updated',
        )


class AdaptiveRecommendationSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)
    subject_name = serializers.CharField(source='subject.name', read_only=True)

    class Meta:
        model = AdaptiveRecommendation
        fields = ('id', 'lesson', 'lesson_title', 'subject', 'subject_name', 'reason', 'priority', 'created_at')
