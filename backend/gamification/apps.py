from django.apps import AppConfig


class GamificationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gamification'

    def ready(self):
        # import signals to register handlers
        try:
            from . import signals  # noqa: F401
        except Exception:
            # avoid raising during migrations or missing deps
            pass
