from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("content", "0004_merge_0003_alter_level_category_0003_subject_unique"),
    ]

    operations = [
        migrations.AddField(
            model_name="lesson",
            name="description",
            field=models.TextField(blank=True, default=""),
        ),
        migrations.AddField(
            model_name="lesson",
            name="visual_assets_json",
            field=models.JSONField(blank=True, null=True),
        ),
    ]
