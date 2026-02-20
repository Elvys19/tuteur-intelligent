from django.core.management.base import BaseCommand

from content.models import Level, Subject, Lesson


class Command(BaseCommand):
    help = "Seed curriculum levels, subjects and sample lessons (Burkina style)"

    def handle(self, *args, **options):
        self.stdout.write("Seeding curriculum...")

        levels_def = [
            ("PRIMARY", "CP1", 1),
            ("PRIMARY", "CP2", 2),
            ("PRIMARY", "CE1", 3),
            ("PRIMARY", "CE2", 4),
            ("PRIMARY", "CM1", 5),
            ("PRIMARY", "CM2", 6),
            ("MIDDLE", "6e", 10),
            ("MIDDLE", "5e", 11),
            ("MIDDLE", "4e", 12),
            ("MIDDLE", "3e", 13),
            ("HIGH", "2nde", 20),
            ("HIGH", "1ere", 21),
            ("HIGH", "Tle", 22),
        ]

        subjects_by_level = {
            "CP1": ["Langage", "Ecriture", "Copie", "Dessin", "Operations", "Dictee"],
            "CP2": ["Langage", "Ecriture", "Copie", "Dessin", "Operations", "Dictee"],
            "CE1": [
                "Observation",
                "Histoire",
                "Geographie",
                "Arithmetique",
                "Grammaire",
                "Conjugaison",
                "Expression ecrite",
                "Expression orale",
                "Geometrie",
                "Systeme metrique",
                "Probleme",
                "Orthographe",
                "Vocabulaire",
            ],
            "CE2": [
                "Observation",
                "Histoire",
                "Geographie",
                "Arithmetique",
                "Grammaire",
                "Conjugaison",
                "Expression ecrite",
                "Expression orale",
                "Geometrie",
                "Systeme metrique",
                "Probleme",
                "Orthographe",
                "Vocabulaire",
            ],
            "CM1": [
                "Histoire Geo",
                "Redaction",
                "Science",
                "Probleme",
                "Operations",
                "Orthographe",
                "Grammaire",
                "Dictee",
                "Puericulture",
                "Vocabulaire",
            ],
            "CM2": [
                "Histoire Geo",
                "Redaction",
                "Science",
                "Probleme",
                "Operations",
                "Orthographe",
                "Grammaire",
                "Dictee",
                "Puericulture",
                "Vocabulaire",
            ],
            "6e": ["Francais", "Anglais", "Maths", "EC", "SVT", "Histoire Geo"],
            "5e": ["Francais", "Anglais", "Maths", "EC", "SVT", "Histoire Geo"],
            "4e": ["Anglais", "Allemand", "Physique-Chimie", "Maths", "Histoire", "Geographie", "Education civique", "SVT"],
            "3e": ["Anglais", "Allemand", "Physique-Chimie", "Maths", "Histoire", "Geographie", "Education civique", "SVT"],
            "2nde": ["Anglais", "Philosophie", "Histoire", "Geographie", "SVT", "Physique-Chimie", "Maths", "Education civique"],
            "1ere": ["Anglais", "Philosophie", "Histoire", "Geographie", "SVT", "Physique-Chimie", "Maths", "Education civique"],
            "Tle": ["Anglais", "Philosophie", "Histoire", "Geographie", "SVT", "Physique-Chimie", "Maths", "Education civique"],
        }

        level_objs = {}
        for category, name, order in levels_def:
            level, created = Level.objects.get_or_create(name=name, defaults={"order": order, "category": category})
            if not created:
                level.order = order
                level.category = category
                level.save(update_fields=["order", "category"])
            level_objs[name] = level

        for level_name, level in level_objs.items():
            subjects = subjects_by_level.get(level_name, [])
            for subject_name in subjects:
                subject_obj, _ = Subject.objects.get_or_create(name=subject_name, level=level)

                existing = Lesson.objects.filter(subject=subject_obj).count()
                if existing == 0:
                    for i in range(1, 3):
                        Lesson.objects.create(
                            title=f"Introduction a {subject_name} - lecon {i}",
                            content=(
                                f"Contenu simple pour {subject_name} (niveau {level.name}) - "
                                f"Lecon {i}. Exemples et explications de base."
                            ),
                            subject=subject_obj,
                        )

        self.stdout.write(self.style.SUCCESS("Curriculum seeded successfully."))
