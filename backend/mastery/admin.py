from django.contrib import admin

from .models import MasteryScore, ReviewItem


@admin.register(MasteryScore)
class MasteryScoreAdmin(admin.ModelAdmin):
    list_display = ("user", "subject", "mastery_score", "streak_correct", "streak_wrong", "last_result", "updated_at")
    list_filter = ("subject", "last_result", "updated_at")
    search_fields = ("user__username", "subject__name")


@admin.register(ReviewItem)
class ReviewItemAdmin(admin.ModelAdmin):
    list_display = ("user", "lesson", "next_review_at", "interval_days", "ease_factor", "last_score", "updated_at")
    list_filter = ("next_review_at", "last_score", "updated_at")
    search_fields = ("user__username", "lesson__title")
