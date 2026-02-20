from django.contrib import admin
from .models import Exercise, Submission, QuizAttempt


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ('id', 'lesson', 'type', 'difficulty', 'curriculum_tag')
    list_filter = ('type', 'difficulty')
    search_fields = ('question', 'curriculum_tag')


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('id', 'exercise', 'user', 'is_correct', 'score', 'created_at')
    list_filter = ('is_correct', 'created_at')
    search_fields = ('answer', 'feedback')


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "lesson", "score", "total", "duration_seconds", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "lesson__title")
