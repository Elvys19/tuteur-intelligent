from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("content", "0005_lesson_description_and_visual_assets"),
    ]

    operations = [
        migrations.AddField(
            model_name="lesson",
            name="estimated_duration_minutes",
            field=models.PositiveIntegerField(default=30),
        ),
        migrations.AddField(
            model_name="lesson",
            name="objectives_json",
            field=models.JSONField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="lesson",
            name="order_index",
            field=models.PositiveIntegerField(default=1),
        ),
        migrations.AddField(
            model_name="lesson",
            name="summary",
            field=models.TextField(blank=True, default=""),
        ),
    ]
