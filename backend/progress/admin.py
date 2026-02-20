from django.contrib import admin
from .models import LessonProgress, Mastery, Recommendation


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'lesson', 'completion_pct', 'last_seen_at')
    list_filter = ('last_seen_at',)


@admin.register(Mastery)
class MasteryAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'subject', 'mastery_score', 'updated_at')
    list_filter = ('updated_at',)


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'lesson', 'reason', 'priority', 'created_at')
    list_filter = ('priority', 'created_at')
