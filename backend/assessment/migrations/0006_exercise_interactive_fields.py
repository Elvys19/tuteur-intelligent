from django.db import migrations, models


def hydrate_interaction_types(apps, schema_editor):
    Exercise = apps.get_model("assessment", "Exercise")
    for exercise in Exercise.objects.all().only("id", "type", "question", "interaction_type"):
        question = (exercise.question or "").lower()
        if exercise.type == "qcm":
            next_type = "qcm"
        elif "dessin" in question or "trace" in question:
            next_type = "drawing"
        elif "comprehension" in question or "compréhension" in question:
            next_type = "comprehension"
        elif "application" in question:
            next_type = "application"
        elif "ouverte" in question:
            next_type = "open"
        else:
            next_type = "short"
        exercise.interaction_type = next_type
        exercise.save(update_fields=["interaction_type"])


class Migration(migrations.Migration):
    dependencies = [
        ("assessment", "0005_quizattempt"),
    ]

    operations = [
        migrations.AddField(
            model_name="exercise",
            name="interaction_type",
            field=models.CharField(
                choices=[
                    ("qcm", "QCM"),
                    ("short", "Reponse courte"),
                    ("open", "Question ouverte"),
                    ("drawing", "Activite de dessin"),
                    ("comprehension", "Question de comprehension"),
                    ("application", "Activite d application"),
                ],
                default="qcm",
                max_length=24,
            ),
        ),
        migrations.AddField(
            model_name="exercise",
            name="media_json",
            field=models.JSONField(blank=True, null=True),
        ),
        migrations.RunPython(hydrate_interaction_types, migrations.RunPython.noop),
    ]
