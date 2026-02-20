from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Promote an existing user to admin (is_staff=True, is_superuser=True)."

    def add_arguments(self, parser):
        parser.add_argument("username", type=str, help="Username to promote")

    def handle(self, *args, **options):
        username = str(options.get("username") or "").strip()
        if not username:
            raise CommandError("username is required")

        User = get_user_model()
        user = User.objects.filter(username=username).first()
        if user is None:
            raise CommandError(f"user '{username}' not found")

        user.is_staff = True
        user.is_superuser = True
        user.save(update_fields=["is_staff", "is_superuser"])

        self.stdout.write(
            self.style.SUCCESS(
                f"User promoted to admin: username={user.username} is_staff={user.is_staff} is_superuser={user.is_superuser}"
            )
        )
