from django.conf import settings
from django.db import models


class ClassGroup(models.Model):
    name = models.CharField(max_length=120)
    level = models.ForeignKey("content.Level", on_delete=models.CASCADE, related_name="class_groups")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="created_class_groups")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("level__order", "name", "-id")

    def __str__(self):
        return f"{self.name} ({self.level.name})"


class ClassMembership(models.Model):
    ROLE_STUDENT = "student"
    ROLE_CHOICES = [
        (ROLE_STUDENT, "Student"),
    ]

    class_group = models.ForeignKey(ClassGroup, on_delete=models.CASCADE, related_name="memberships")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="class_memberships")
    role = models.CharField(max_length=20, default=ROLE_STUDENT, choices=ROLE_CHOICES)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("class_group", "student")
        ordering = ("class_group__name", "student__username")

    def __str__(self):
        return f"{self.student} -> {self.class_group}"


class ClassAssignment(models.Model):
    class_group = models.ForeignKey(ClassGroup, on_delete=models.CASCADE, related_name="assignments")
    subject = models.ForeignKey("content.Subject", null=True, blank=True, on_delete=models.SET_NULL, related_name="class_assignments")
    lesson = models.ForeignKey("content.Lesson", null=True, blank=True, on_delete=models.SET_NULL, related_name="class_assignments")
    assigned_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ("-assigned_at", "-id")

    def __str__(self):
        return f"Affectation {self.id} - {self.class_group.name}"
