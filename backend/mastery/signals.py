from datetime import timedelta

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from assessment.models import Submission
from .models import MasteryScore, ReviewItem


@receiver(post_save, sender=Submission)
def update_mastery_and_review(sender, instance, created, **kwargs):
    if not created:
        return
    if not instance.user_id:
        return

    exercise = instance.exercise
    lesson = exercise.lesson
    subject = lesson.subject
    is_correct = bool(instance.is_correct)

    mastery, _ = MasteryScore.objects.get_or_create(
        user=instance.user,
        subject=subject,
        defaults={
            "mastery_score": 50.0,
            "streak_correct": 0,
            "streak_wrong": 0,
            "last_result": None,
        },
    )

    current_score = float(mastery.mastery_score or 50.0)
    if is_correct:
        mastery.streak_correct = (mastery.streak_correct or 0) + 1
        mastery.streak_wrong = 0
        current_score = min(100.0, current_score + 8.0 + min(4.0, mastery.streak_correct * 0.6))
    else:
        mastery.streak_wrong = (mastery.streak_wrong or 0) + 1
        mastery.streak_correct = 0
        current_score = max(0.0, current_score - (10.0 + min(5.0, mastery.streak_wrong * 0.8)))

    mastery.mastery_score = current_score
    mastery.last_result = is_correct
    mastery.save()

    now = timezone.now()
    review, _ = ReviewItem.objects.get_or_create(
        user=instance.user,
        lesson=lesson,
        defaults={
            "next_review_at": now + timedelta(days=1),
            "interval_days": 1,
            "ease_factor": 2.5,
            "last_score": 0,
        },
    )

    interval_days = max(1, int(review.interval_days or 1))
    ease_factor = float(review.ease_factor or 2.5)

    if is_correct:
        interval_days = max(1, round(interval_days * ease_factor))
        ease_factor = min(3.0, ease_factor + 0.1)
    else:
        interval_days = 1
        ease_factor = max(1.3, ease_factor - 0.2)

    review.interval_days = interval_days
    review.ease_factor = ease_factor
    review.last_score = 1 if is_correct else 0
    review.next_review_at = now + timedelta(days=interval_days)
    review.save()
