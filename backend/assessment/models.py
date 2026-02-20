from django.db import models
from django.conf import settings


class Exercise(models.Model):
    TYPE_QCM = 'qcm'
    TYPE_SHORT = 'short'
    INTERACTION_OPEN = "open"
    INTERACTION_DRAWING = "drawing"
    INTERACTION_COMPREHENSION = "comprehension"
    INTERACTION_APPLICATION = "application"
    INTERACTION_CHOICES = [
        (TYPE_QCM, "QCM"),
        (TYPE_SHORT, "Reponse courte"),
        (INTERACTION_OPEN, "Question ouverte"),
        (INTERACTION_DRAWING, "Activite de dessin"),
        (INTERACTION_COMPREHENSION, "Question de comprehension"),
        (INTERACTION_APPLICATION, "Activite d application"),
    ]
    TYPE_CHOICES = [
        (TYPE_QCM, 'QCM'),
        (TYPE_SHORT, 'Reponse courte'),
    ]

    lesson = models.ForeignKey('content.Lesson', on_delete=models.CASCADE, related_name='exercises')
    type = models.CharField(max_length=16, choices=TYPE_CHOICES)
    question = models.TextField()
    interaction_type = models.CharField(max_length=24, choices=INTERACTION_CHOICES, default=TYPE_QCM)
    choices_json = models.JSONField(null=True, blank=True)
    media_json = models.JSONField(null=True, blank=True)
    correct_answer = models.TextField()
    difficulty = models.IntegerField(default=3)
    curriculum_tag = models.CharField(max_length=128, null=True, blank=True)
    created_by_ai = models.BooleanField(default=False)
    ai_reason = models.TextField(null=True, blank=True)
    ai_owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='ai_generated_exercises',
    )

    def __str__(self):
        return f"Exercise {self.id} - {self.lesson}"


class Submission(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name='submissions')
    answer = models.TextField()
    is_correct = models.BooleanField(default=False)
    score = models.FloatField(default=0.0)
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Submission {self.id} for Exercise {self.exercise_id}"


class QuizAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quiz_attempts")
    lesson = models.ForeignKey("content.Lesson", on_delete=models.CASCADE, related_name="quiz_attempts")
    score = models.IntegerField(default=0)
    total = models.IntegerField(default=0)
    duration_seconds = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"QuizAttempt user={self.user_id} lesson={self.lesson_id} score={self.score}/{self.total}"
