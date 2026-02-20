from django.db import transaction

from .models import AdaptiveRecommendation, Mastery, Recommendation, StudentMastery


def clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def _compute_accuracy(queryset):
    rows = list(queryset[:20])
    if not rows:
        return 0.0, 0
    total = len(rows)
    correct = sum(1 for row in rows if row.is_correct)
    return correct / total, total


def _update_or_create_student_mastery(user, subject, lesson, accuracy):
    score = round(accuracy * 100, 2)
    if lesson is None:
        mastery = StudentMastery.objects.filter(user=user, subject=subject, lesson__isnull=True).first()
        if mastery is None:
            mastery = StudentMastery.objects.create(
                user=user,
                subject=subject,
                lesson=None,
                mastery_score=score,
                difficulty_hint=2,
            )
            return mastery
    else:
        mastery, _ = StudentMastery.objects.get_or_create(
            user=user,
            subject=subject,
            lesson=lesson,
            defaults={"mastery_score": score, "difficulty_hint": 2},
        )

    old_diff = mastery.difficulty_hint or 2
    if accuracy >= 0.80:
        new_diff = clamp(old_diff + 1, 1, 5)
    elif accuracy <= 0.40:
        new_diff = clamp(old_diff - 1, 1, 5)
    else:
        new_diff = old_diff

    mastery.mastery_score = score
    mastery.difficulty_hint = new_diff
    mastery.save(update_fields=["mastery_score", "difficulty_hint", "last_updated"])
    return mastery


@transaction.atomic
def update_mastery_on_submission(user, subject, lesson, correct: bool):
    if user is None or subject is None:
        return None

    from assessment.models import Submission

    subject_submissions = Submission.objects.filter(
        user=user,
        exercise__lesson__subject=subject,
    ).order_by("-created_at")
    subject_accuracy, _ = _compute_accuracy(subject_submissions)

    lesson_submissions = Submission.objects.filter(
        user=user,
        exercise__lesson=lesson,
    ).order_by("-created_at")
    lesson_accuracy, _ = _compute_accuracy(lesson_submissions)

    mastery, _ = Mastery.objects.get_or_create(user=user, subject=subject, defaults={"mastery_score": 0})
    mastery.mastery_score = int(round(subject_accuracy * 100))
    mastery.save(update_fields=["mastery_score", "updated_at"])

    subject_mastery = _update_or_create_student_mastery(
        user=user,
        subject=subject,
        lesson=None,
        accuracy=subject_accuracy,
    )
    lesson_mastery = _update_or_create_student_mastery(
        user=user,
        subject=subject,
        lesson=lesson,
        accuracy=lesson_accuracy,
    )

    if subject_accuracy <= 0.40:
        Recommendation.objects.get_or_create(
            user=user,
            lesson=lesson,
            defaults={"reason": "Revisez cette lecon pour renforcer les bases.", "priority": 60},
        )
        AdaptiveRecommendation.objects.create(
            user=user,
            lesson=lesson,
            subject=subject,
            reason="Des erreurs recentes indiquent un besoin de consolidation sur cette lecon.",
            priority=5,
        )
    elif subject_accuracy >= 0.80:
        AdaptiveRecommendation.objects.create(
            user=user,
            lesson=lesson,
            subject=subject,
            reason="Bonne progression: exercices plus difficiles recommandes pour continuer.",
            priority=2,
        )

    return {
        "mastery": mastery,
        "subject_mastery": subject_mastery,
        "lesson_mastery": lesson_mastery,
    }
