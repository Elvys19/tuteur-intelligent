from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("api", "0003_userprofile_class_level"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="userprofile",
            name="class_level",
        ),
        migrations.RemoveField(
            model_name="userprofile",
            name="class_name",
        ),
    ]

