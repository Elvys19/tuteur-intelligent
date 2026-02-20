from django.conf import settings
from django.db import models


class AdaptiveProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="adaptive_profile")
    current_difficulty = models.IntegerField(default=2)
    accuracy_rate = models.FloatField(default=0.0)
    last_5_results = models.JSONField(default=list, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-updated_at",)

    def __str__(self):
        return f"{self.user} - diff {self.current_difficulty} - acc {self.accuracy_rate:.1f}"
