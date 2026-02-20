"""Add category field to Level model."""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('content', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='level',
            name='category',
            field=models.CharField(choices=[('PRIMARY', 'Primaire'), ('MIDDLE', 'Collège'), ('HIGH', 'Lycée')], default='PRIMARY', max_length=10),
            preserve_default=False,
        ),
    ]
