from django.core.management.base import BaseCommand, CommandError
from django.db import connection


class Command(BaseCommand):
    help = "Test active database connection and print engine details."

    def handle(self, *args, **options):
        db_settings = connection.settings_dict
        engine = db_settings.get("ENGINE", "")
        name = db_settings.get("NAME", "")
        host = db_settings.get("HOST", "")
        port = db_settings.get("PORT", "")

        self.stdout.write(f"DB engine: {engine}")
        self.stdout.write(f"DB name: {name}")
        if host:
            self.stdout.write(f"DB host: {host}")
        if port:
            self.stdout.write(f"DB port: {port}")

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                row = cursor.fetchone()
            self.stdout.write(self.style.SUCCESS(f"Connection OK. Probe result: {row[0]}"))
        except Exception as exc:
            message = (
                "Database connection failed. "
                "Check MySQL server availability and DB env vars (DB_ENGINE, DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT). "
                f"Details: {exc}"
            )
            raise CommandError(message)
