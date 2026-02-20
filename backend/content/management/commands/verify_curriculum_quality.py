from django.core.management.base import BaseCommand, CommandError
from django.db.models import Count, Q

from assessment.models import Exercise
from content.models import Lesson, Subject

TARGET_LEVELS = {"CP1", "CP2", "CE1", "CE2", "CM1", "CM2", "6e", "5e", "4e", "3e", "2nde", "1ere", "Tle"}


class Command(BaseCommand):
    help = "Verifie le volume minimal de lecons/exercices par matiere."

    def add_arguments(self, parser):
        parser.add_argument(
            "--strict",
            action="store_true",
            help="Retourne une erreur non-zero si des anomalies sont detectees.",
        )

    def handle(self, *args, **options):
        strict = options.get("strict", False)
        issues = []

        subjects = (
            Subject.objects.select_related("level")
            .filter(level__name__in=TARGET_LEVELS)
            .annotate(lesson_count=Count("lessons"))
            .order_by("level__order", "name")
        )

        for subject in subjects:
            if subject.lesson_count < 8:
                issues.append(
                    f"[LECONS] {subject.level.name} / {subject.name}: {subject.lesson_count} (< 8)"
                )

        lessons = (
            Lesson.objects.select_related("subject__level")
            .filter(subject__level__name__in=TARGET_LEVELS)
            .annotate(
                ex_count=Count("exercises"),
                qcm_count=Count("exercises", filter=Q(exercises__type=Exercise.TYPE_QCM)),
                short_count=Count("exercises", filter=Q(exercises__type=Exercise.TYPE_SHORT)),
            )
            .order_by("subject__level__order", "subject__name", "id")
        )

        for lesson in lessons:
            if lesson.ex_count < 10:
                issues.append(
                    f"[EXERCICES] {lesson.subject.level.name} / {lesson.subject.name} / {lesson.title}: {lesson.ex_count} (< 10)"
                )
            if lesson.qcm_count < 6:
                issues.append(
                    f"[QCM] {lesson.subject.level.name} / {lesson.subject.name} / {lesson.title}: {lesson.qcm_count} (< 6)"
                )
            if lesson.short_count < 4:
                issues.append(
                    f"[SHORT] {lesson.subject.level.name} / {lesson.subject.name} / {lesson.title}: {lesson.short_count} (< 4)"
                )

        self.stdout.write(f"Subjects verifies: {subjects.count()}")
        self.stdout.write(f"Lessons verifies: {lessons.count()}")

        if issues:
            self.stdout.write(self.style.WARNING("Anomalies detectees:"))
            for issue in issues:
                self.stdout.write(f" - {issue}")
            if strict:
                raise CommandError(f"{len(issues)} anomalies detectees.")
        else:
            self.stdout.write(self.style.SUCCESS("Verification OK: aucun probleme detecte."))
