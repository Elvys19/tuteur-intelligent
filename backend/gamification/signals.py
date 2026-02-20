from datetime import date, timedelta
import logging

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.utils import OperationalError

from assessment.models import Submission
from .models import GamificationProfile, Badge, UserBadge

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Submission)
def handle_submission_gamification(sender, instance, created, **kwargs):
    """Update gamification profile and award badges on submission.

    This handler must never raise database-related errors during normal request
    processing (e.g. when migrations haven't run). Any OperationalError or
    unexpected Exception will be logged and the handler will return early.
    """
    if not created:
        return

    try:
        user = instance.user
        if user is None:
            return

        profile, _ = GamificationProfile.objects.get_or_create(user=user)

        # XP: +10 if correct, +2 otherwise
        xp_gain = 10 if instance.is_correct else 2
        profile.xp_total = (profile.xp_total or 0) + xp_gain

        today = date.today()
        if profile.last_activity_date:
            yesterday = today - timedelta(days=1)
            if profile.last_activity_date == yesterday:
                profile.streak_days = (profile.streak_days or 0) + 1
            elif profile.last_activity_date == today:
                # same day activity, do not change streak
                pass
            else:
                profile.streak_days = 1
        else:
            profile.streak_days = 1

        profile.last_activity_date = today

        # Badge awarding helpers
        def award_badge(badge_name, description='', icon='', xp_reward=None):
            badge, _ = Badge.objects.get_or_create(
                name=badge_name,
                defaults={'description': description, 'icon': icon, 'xp_reward': xp_reward},
            )
            _, created_ub = UserBadge.objects.get_or_create(user=user, badge=badge)
            if created_ub and badge.xp_reward:
                profile.xp_total = (profile.xp_total or 0) + badge.xp_reward

        # First correct submission
        if instance.is_correct:
            prior_correct = Submission.objects.filter(user=user, is_correct=True).exclude(pk=instance.pk).count()
            if prior_correct == 0:
                award_badge(
                    'Premiere bonne reponse',
                    description='Votre premiere reponse correcte',
                    icon='🏅',
                    xp_reward=5,
                )

        # 10 correct answers
        if instance.is_correct:
            total_correct = Submission.objects.filter(user=user, is_correct=True).count()
            if total_correct >= 10:
                award_badge(
                    '10 bonnes reponses',
                    description='Repondre correctement a 10 questions',
                    icon='🎯',
                    xp_reward=50,
                )

        # 7-day streak
        if profile.streak_days and profile.streak_days >= 7:
            award_badge('Serie de 7 jours', description='Maintenir une serie de 7 jours', icon='🔥', xp_reward=100)

        # Math Beginner: first correct in Math subject
        try:
            lesson = instance.exercise.lesson
            subject_name = (lesson.subject.name or '').lower()
            if instance.is_correct and 'math' in subject_name:
                # ensure it's the first correct in math
                prior_math_correct = Submission.objects.filter(
                    user=user,
                    is_correct=True,
                    exercise__lesson__subject__name__icontains='math',
                ).exclude(pk=instance.pk).count()
                if prior_math_correct == 0:
                    award_badge(
                        'Debutant en maths',
                        description='Premiere bonne reponse en mathematiques',
                        icon='➗',
                        xp_reward=10,
                    )
        except Exception:
            # if relation missing, skip Math badge
            pass

        profile.save()
    except OperationalError as op_err:
        logger.exception('Gamification skipped due to DB OperationalError: %s', op_err)
        return
    except Exception as exc:
        logger.exception('Unexpected error in gamification signal; skipping: %s', exc)
        return
