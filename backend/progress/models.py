from django.db import models
from django.conf import settings


class LessonProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson = models.ForeignKey('content.Lesson', on_delete=models.CASCADE, related_name='progress')
    completion_pct = models.FloatField(default=0.0)
    last_seen_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'lesson')

    def __str__(self):
        return f"{self.user} - {self.lesson} ({self.completion_pct}%)"


class Mastery(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='masteries')
    subject = models.ForeignKey('content.Subject', on_delete=models.CASCADE, related_name='masteries')
    mastery_score = models.IntegerField(default=0)  # 0-100
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'subject')

    def __str__(self):
        return f"{self.user} - {self.subject} ({self.mastery_score})"


class StudentMastery(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_masteries')
    subject = models.ForeignKey('content.Subject', on_delete=models.CASCADE, related_name='student_masteries')
    lesson = models.ForeignKey('content.Lesson', null=True, blank=True, on_delete=models.CASCADE, related_name='student_masteries')
    mastery_score = models.FloatField(default=0.0)
    difficulty_hint = models.IntegerField(default=2)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'subject']),
            models.Index(fields=['user', 'lesson']),
        ]

    def __str__(self):
        lesson_part = self.lesson_id if self.lesson_id else "subject"
        return f"{self.user} - {self.subject} - {lesson_part} ({self.mastery_score:.1f})"


class Recommendation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recommendations')
    lesson = models.ForeignKey('content.Lesson', on_delete=models.CASCADE, related_name='recommendations')
    reason = models.CharField(max_length=255)
    priority = models.IntegerField(default=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-priority', 'created_at']

    def __str__(self):
        return f"Rec for {self.user}: {self.lesson} ({self.priority})"


class AdaptiveRecommendation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='adaptive_recommendations')
    lesson = models.ForeignKey('content.Lesson', on_delete=models.CASCADE, related_name='adaptive_recommendations')
    subject = models.ForeignKey('content.Subject', on_delete=models.CASCADE, related_name='adaptive_recommendations')
    reason = models.TextField()
    priority = models.IntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-priority', '-created_at']

    def __str__(self):
        return f"Adaptive rec for {self.user}: {self.lesson} ({self.priority})"
