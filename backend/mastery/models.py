from django.conf import settings
from django.db import models


class MasteryScore(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mastery_scores")
    subject = models.ForeignKey("content.Subject", on_delete=models.CASCADE, related_name="mastery_scores")
    mastery_score = models.FloatField(default=50.0)
    streak_correct = models.IntegerField(default=0)
    streak_wrong = models.IntegerField(default=0)
    last_result = models.BooleanField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "subject")
        ordering = ("subject__level__order", "subject__name")

    def __str__(self):
        return f"{self.user} - {self.subject} ({self.mastery_score:.1f})"


class ReviewItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="review_items")
    lesson = models.ForeignKey("content.Lesson", on_delete=models.CASCADE, related_name="review_items")
    next_review_at = models.DateTimeField()
    interval_days = models.IntegerField(default=1)
    ease_factor = models.FloatField(default=2.5)
    last_score = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "lesson")
        ordering = ("next_review_at",)

    def __str__(self):
        return f"{self.user} - {self.lesson} @ {self.next_review_at}"
