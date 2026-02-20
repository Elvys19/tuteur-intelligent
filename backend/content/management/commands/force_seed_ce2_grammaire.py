from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject
from content.management.commands.seed_ce2_grammaire import LESSONS_DATA


class Command(BaseCommand):
    help = "Force seed CE2 > Grammaire: purge totale puis recreation des lecons et exercices."

    @transaction.atomic
    def handle(self, *args, **options):
        db_engine = settings.DATABASES.get("default", {}).get("ENGINE", "unknown")
        self.stdout.write(f"DB engine: {db_engine}")

        ce2_levels = Level.objects.filter(name__iexact="CE2").order_by("id")
        level = ce2_levels.first()
        if level is None:
            level = Level.objects.create(name="CE2", order=4, category="PRIMARY")
            self.stdout.write("CE2 level created.")
        else:
            updates = []
            if level.name != "CE2":
                level.name = "CE2"
                updates.append("name")
            if level.category != "PRIMARY":
                level.category = "PRIMARY"
                updates.append("category")
            if updates:
                level.save(update_fields=updates)

        grammar_subjects_qs = Subject.objects.filter(level__in=ce2_levels, name__iexact="Grammaire")
        if not grammar_subjects_qs.exists():
            grammar_subjects_qs = Subject.objects.filter(level=level, name__iexact="Grammaire")

        lessons_qs = Lesson.objects.filter(subject__in=grammar_subjects_qs)
        exercises_qs = Exercise.objects.filter(lesson__in=lessons_qs)

        deleted_subjects = grammar_subjects_qs.count()
        deleted_lessons = lessons_qs.count()
        deleted_exercises = exercises_qs.count()

        exercises_qs.delete()
        lessons_qs.delete()
        grammar_subjects_qs.delete()

        self.stdout.write(
            f"Deleted {deleted_subjects} subjects, {deleted_lessons} lessons, {deleted_exercises} exercises"
        )

        subject = Subject.objects.create(level=level, name="Grammaire")

        created_lessons = 0
        created_exercises = 0

        for lesson_data in LESSONS_DATA:
            lesson = Lesson.objects.create(
                title=lesson_data["title"],
                content=lesson_data["content_html"],
                subject=subject,
            )
            created_lessons += 1

            curriculum_tag = f"BF_CE2_GRAMMAIRE_{lesson_data['theme_slug']}"
            rows = []
            for index, row in enumerate(lesson_data["exercises"], start=1):
                if index <= 4:
                    difficulty = 1
                elif index <= 8:
                    difficulty = 2
                else:
                    difficulty = 3
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=row["type"],
                        question=row["question"],
                        choices_json=row["choices_json"],
                        correct_answer=row["correct_answer"],
                        difficulty=difficulty,
                        curriculum_tag=curriculum_tag,
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            created_exercises += len(rows)

        self.stdout.write(
            f"Created 1 subject, {created_lessons} lessons, {created_exercises} exercises"
        )
