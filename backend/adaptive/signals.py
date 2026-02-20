from django.db.models import Count, Q
from django.db.models.signals import post_save
from django.dispatch import receiver

from assessment.models import Submission

from .models import AdaptiveProfile


@receiver(post_save, sender=Submission)
def update_adaptive_profile_on_submission(sender, instance, created, **kwargs):
    if not created or not instance.user_id:
        return

    profile, _ = AdaptiveProfile.objects.get_or_create(user=instance.user)

    results = list(profile.last_5_results or [])
    results.append(bool(instance.is_correct))
    results = results[-5:]

    submissions_stats = Submission.objects.filter(user=instance.user).aggregate(
        total=Count("id"),
        correct=Count("id", filter=Q(is_correct=True)),
    )
    total = int(submissions_stats.get("total") or 0)
    correct = int(submissions_stats.get("correct") or 0)
    accuracy = (correct / total * 100.0) if total else 0.0

    difficulty = int(profile.current_difficulty or 2)
    if len(results) >= 3 and all(results[-3:]):
        difficulty = min(5, difficulty + 1)
    elif len(results) >= 2 and all(not value for value in results[-2:]):
        difficulty = max(1, difficulty - 1)

    profile.last_5_results = results
    profile.accuracy_rate = round(accuracy, 2)
    profile.current_difficulty = difficulty
    profile.save(update_fields=["last_5_results", "accuracy_rate", "current_difficulty", "updated_at"])
