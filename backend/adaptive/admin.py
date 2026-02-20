from django.contrib import admin

from .models import AdaptiveProfile


@admin.register(AdaptiveProfile)
class AdaptiveProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "current_difficulty", "accuracy_rate", "updated_at")
    search_fields = ("user__username", "user__email")
    list_filter = ("current_difficulty", "updated_at")
