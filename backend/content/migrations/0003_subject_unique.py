"""Add unique constraint on (level, name) for Subject."""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('content', '0002_add_category'),
    ]

    operations = [
        migrations.AddConstraint(
            model_name='subject',
            constraint=models.UniqueConstraint(fields=['level', 'name'], name='unique_subject_per_level'),
        ),
    ]
