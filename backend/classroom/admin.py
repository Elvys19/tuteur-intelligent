from django.contrib import admin

from .models import ClassAssignment, ClassGroup, ClassMembership


@admin.register(ClassGroup)
class ClassGroupAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "level", "created_by", "created_at")
    list_filter = ("level", "created_at")
    search_fields = ("name", "level__name", "created_by__username")


@admin.register(ClassMembership)
class ClassMembershipAdmin(admin.ModelAdmin):
    list_display = ("id", "class_group", "student", "role", "joined_at")
    list_filter = ("role", "joined_at", "class_group")
    search_fields = ("class_group__name", "student__username", "student__email")


@admin.register(ClassAssignment)
class ClassAssignmentAdmin(admin.ModelAdmin):
    list_display = ("id", "class_group", "subject", "lesson", "assigned_at")
    list_filter = ("assigned_at", "class_group", "subject")
    search_fields = ("class_group__name", "subject__name", "lesson__title")
