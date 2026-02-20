from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create or update an admin user (is_staff + is_superuser)."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True, help="Admin username")
        parser.add_argument("--email", default="", help="Admin email")
        parser.add_argument("--password", required=True, help="Admin password")

    def handle(self, *args, **options):
        username = str(options["username"]).strip()
        email = str(options.get("email") or "").strip()
        password = str(options["password"]).strip()

        if not username:
            raise CommandError("username is required")
        if not password:
            raise CommandError("password is required")

        User = get_user_model()
        user = User.objects.filter(username=username).first()

        if user is None:
            user = User.objects.create_user(username=username, email=email or None, password=password)
            action = "created"
        else:
            if email:
                user.email = email
            user.set_password(password)
            action = "updated"

        user.is_staff = True
        user.is_superuser = True
        user.save()

        self.stdout.write(self.style.SUCCESS(f"Admin user {action}: {user.username}"))
