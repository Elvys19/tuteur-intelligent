from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count

from content.models import Lesson, Subject


LESSON_TITLES = [
    "Introduction à {subject}",
    "Bases de {subject}",
    "Exercices de {subject}",
    "Méthodes de {subject}",
    "Révision de {subject}",
]


class Command(BaseCommand):
    help = "Génère automatiquement 5 leçons par matière en fonction du niveau."

    def _level_profile(self, level_name):
        name = (level_name or "").strip().lower()
        if name.startswith(("cp", "ce", "cm")):
            return {
                "intro": "Cette leçon explique les bases de {subject} pour le niveau {level}.",
                "objectifs": [
                    "Comprendre les notions simples",
                    "Apprendre pas à pas",
                    "S'exercer facilement",
                ],
                "explication": "Le vocabulaire est simple et les phrases sont courtes pour bien comprendre.",
                "exemple": "Un exemple concret lié au quotidien de l'élève.",
                "conclusion": "On retient l'essentiel avec des idées claires.",
            }
        if name in {"6e", "6ème", "5e", "5ème", "4e", "4ème", "3e", "3ème"}:
            return {
                "intro": "Cette leçon présente les bases de {subject} pour le niveau {level}.",
                "objectifs": [
                    "Comprendre les notions principales",
                    "Appliquer avec des exemples",
                    "Renforcer la méthode de travail",
                ],
                "explication": "La leçon combine explications structurées et exemples pratiques.",
                "exemple": "Un exemple guidé avec étapes pour mieux appliquer la notion.",
                "conclusion": "Un résumé des points importants et des erreurs à éviter.",
            }
        return {
            "intro": "Cette leçon approfondit {subject} pour le niveau {level}.",
            "objectifs": [
                "Maîtriser les concepts clés",
                "Développer le raisonnement",
                "Résoudre des situations complexes",
            ],
            "explication": "L'approche est plus approfondie avec raisonnement et justification.",
            "exemple": "Un exemple appliqué avec analyse des choix et de la méthode.",
            "conclusion": "Une synthèse des idées essentielles et des pistes de révision.",
        }

    def _build_content(self, subject_name, level_name):
        profile = self._level_profile(level_name)
        return (
            "<h2>Introduction</h2>"
            f"<p>{profile['intro'].format(subject=subject_name, level=level_name)}</p>"
            "<h3>Objectifs</h3>"
            "<ul>"
            f"<li>{profile['objectifs'][0]}</li>"
            f"<li>{profile['objectifs'][1]}</li>"
            f"<li>{profile['objectifs'][2]}</li>"
            "</ul>"
            "<h3>Explication</h3>"
            f"<p>{profile['explication']}</p>"
            "<h3>Exemple</h3>"
            f"<p>{profile['exemple']}</p>"
            "<h3>Conclusion</h3>"
            f"<p>{profile['conclusion']}</p>"
        )

    @transaction.atomic
    def handle(self, *args, **options):
        subjects = list(
            Subject.objects.select_related("level")
            .annotate(lesson_count=Count("lessons"))
            .order_by("level__order", "name")
        )

        lessons_to_create = []
        skipped = 0

        for subject in subjects:
            if subject.lesson_count > 0:
                skipped += 1
                continue

            for pattern in LESSON_TITLES:
                title = pattern.format(subject=subject.name)
                content = self._build_content(subject.name, subject.level.name)
                lessons_to_create.append(
                    Lesson(
                        title=title,
                        content=content,
                        subject=subject,
                    )
                )

        if lessons_to_create:
            Lesson.objects.bulk_create(lessons_to_create, batch_size=500)

        total_lessons = Lesson.objects.count()

        self.stdout.write("✔ Subjects scanned")
        self.stdout.write(f"✔ Lessons created: {len(lessons_to_create)}")
        self.stdout.write(f"✔ Lessons skipped: {skipped}")
        self.stdout.write(f"✔ Total lessons: {total_lessons}")
