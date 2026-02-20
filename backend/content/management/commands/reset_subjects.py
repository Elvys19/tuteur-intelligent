from django.core.management.base import BaseCommand
from django.db import transaction

from content.models import Level, Subject


LEVEL_DEFINITIONS = [
    {
        "name": "CP1",
        "aliases": ["CP1"],
        "category": "PRIMARY",
        "order": 1,
        "subjects": [
            "Langage",
            "Écriture",
            "Copie",
            "Dessin",
            "Operations",
            "Dictée",
        ],
    },
    {
        "name": "CP2",
        "aliases": ["CP2"],
        "category": "PRIMARY",
        "order": 2,
        "subjects": [
            "Langage",
            "Écriture",
            "Copie",
            "Dessin",
            "Operations",
            "Dictée",
        ],
    },
    {
        "name": "CE1",
        "aliases": ["CE1"],
        "category": "PRIMARY",
        "order": 3,
        "subjects": [
            "Exercice d'observation",
            "Histoire",
            "Géographie",
            "Arithmétique",
            "Grammaire",
            "Conjugaison",
            "Expression écrite",
            "Expression orale",
            "Géométrie",
            "Système métrique",
            "Problème",
            "Orthographe",
            "Vocabulaire",
        ],
    },
    {
        "name": "CE2",
        "aliases": ["CE2"],
        "category": "PRIMARY",
        "order": 4,
        "subjects": [
            "Exercice d'observation",
            "Histoire",
            "Géographie",
            "Arithmétique",
            "Grammaire",
            "Conjugaison",
            "Expression écrite",
            "Expression orale",
            "Géométrie",
            "Système métrique",
            "Problème",
            "Orthographe",
            "Vocabulaire",
        ],
    },
    {
        "name": "CM1",
        "aliases": ["CM1"],
        "category": "PRIMARY",
        "order": 5,
        "subjects": [
            "Histoire",
            "Géographie",
            "Rédaction",
            "Science",
            "Problème",
            "Opération",
            "Orthographe",
            "Grammaire",
            "Dictée",
            "Puériculture",
            "Vocabulaire",
        ],
    },
    {
        "name": "CM2",
        "aliases": ["CM2"],
        "category": "PRIMARY",
        "order": 6,
        "subjects": [
            "Histoire",
            "Géographie",
            "Rédaction",
            "Science",
            "Problème",
            "Opération",
            "Orthographe",
            "Grammaire",
            "Dictée",
            "Puériculture",
            "Vocabulaire",
        ],
    },
    {
        "name": "6ème",
        "aliases": ["6ème", "6e"],
        "category": "MIDDLE",
        "order": 10,
        "subjects": [
            "Français",
            "Anglais",
            "Maths",
            "Éducation civique",
            "SVT",
            "Histoire",
            "Géographie",
        ],
    },
    {
        "name": "5ème",
        "aliases": ["5ème", "5e"],
        "category": "MIDDLE",
        "order": 11,
        "subjects": [
            "Français",
            "Anglais",
            "Maths",
            "Éducation civique",
            "SVT",
            "Histoire",
            "Géographie",
        ],
    },
    {
        "name": "4ème",
        "aliases": ["4ème", "4e"],
        "category": "MIDDLE",
        "order": 12,
        "subjects": [
            "Anglais",
            "Allemand",
            "Physique-Chimie",
            "Histoire",
            "Géographie",
            "Éducation civique",
            "SVT",
        ],
    },
    {
        "name": "3ème",
        "aliases": ["3ème", "3e"],
        "category": "MIDDLE",
        "order": 13,
        "subjects": [
            "Anglais",
            "Allemand",
            "Physique-Chimie",
            "Histoire",
            "Géographie",
            "Éducation civique",
            "SVT",
        ],
    },
    {
        "name": "2nde",
        "aliases": ["2nde"],
        "category": "HIGH",
        "order": 20,
        "subjects": [
            "Anglais",
            "Philosophie",
            "Histoire",
            "Géographie",
            "SVT",
            "Physique-Chimie",
            "Maths",
            "Éducation civique",
        ],
    },
    {
        "name": "1ère",
        "aliases": ["1ère", "1ere"],
        "category": "HIGH",
        "order": 21,
        "subjects": [
            "Anglais",
            "Philosophie",
            "Histoire",
            "Géographie",
            "SVT",
            "Physique-Chimie",
            "Maths",
            "Éducation civique",
        ],
    },
    {
        "name": "Tle",
        "aliases": ["Tle"],
        "category": "HIGH",
        "order": 22,
        "subjects": [
            "Anglais",
            "Philosophie",
            "Histoire",
            "Géographie",
            "SVT",
            "Physique-Chimie",
            "Maths",
            "Éducation civique",
        ],
    },
]


class Command(BaseCommand):
    help = "Reset all subjects and insert the official grouped curriculum."

    def _get_or_create_level(self, *, canonical_name, aliases, category, order):
        level = Level.objects.filter(name__in=aliases).order_by("id").first()
        if level:
            updates = []
            if level.name != canonical_name:
                level.name = canonical_name
                updates.append("name")
            if level.category != category:
                level.category = category
                updates.append("category")
            if level.order != order:
                level.order = order
                updates.append("order")
            if updates:
                level.save(update_fields=updates)
            return level

        level, _ = Level.objects.get_or_create(
            name=canonical_name,
            defaults={"category": category, "order": order},
        )
        if level.category != category or level.order != order:
            level.category = category
            level.order = order
            level.save(update_fields=["category", "order"])
        return level

    @transaction.atomic
    def handle(self, *args, **options):
        Subject.objects.all().delete()
        self.stdout.write("✔ Subjects cleared")

        to_create = []
        for level_def in LEVEL_DEFINITIONS:
            level = self._get_or_create_level(
                canonical_name=level_def["name"],
                aliases=level_def["aliases"],
                category=level_def["category"],
                order=level_def["order"],
            )

            subject_names = list(level_def["subjects"])

            if level.name == "3ème":
                subject_names = [name for name in subject_names if name != "Éducation civique"]

            if level.name == "Tle":
                subject_names = [name for name in subject_names if name != "Éducation civique"]

            for subject_name in subject_names:
                to_create.append(Subject(level=level, name=subject_name))

        Subject.objects.bulk_create(to_create, batch_size=500)

        total = Subject.objects.count()
        self.stdout.write("✔ Subjects inserted")
        self.stdout.write(f"✔ Total count: {total}")
