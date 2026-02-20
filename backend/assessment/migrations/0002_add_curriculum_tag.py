from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('assessment', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='exercise',
            name='curriculum_tag',
            field=models.CharField(blank=True, max_length=128, null=True),
        ),
    ]
