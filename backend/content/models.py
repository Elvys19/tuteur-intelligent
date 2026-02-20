from django.db import models


class Level(models.Model):
    name = models.CharField(max_length=128)
    order = models.IntegerField()

    CATEGORY_CHOICES = [
        ('PRIMARY', 'Primaire'),
        ('MIDDLE', 'Collège'),
        ('HIGH', 'Lycée'),
    ]
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, default='PRIMARY')

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.name}"


class Subject(models.Model):
    name = models.CharField(max_length=128)
    level = models.ForeignKey(Level, on_delete=models.CASCADE, related_name='subjects')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['level', 'name'], name='unique_subject_per_level')
        ]

    def __str__(self):
        return f"{self.name} ({self.level})"


class Lesson(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    summary = models.TextField(blank=True, default="")
    order_index = models.PositiveIntegerField(default=1)
    estimated_duration_minutes = models.PositiveIntegerField(default=30)
    objectives_json = models.JSONField(null=True, blank=True)
    content = models.TextField()
    visual_assets_json = models.JSONField(null=True, blank=True)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='lessons')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['subject_id', 'order_index', '-created_at']

    def __str__(self):
        return self.title
