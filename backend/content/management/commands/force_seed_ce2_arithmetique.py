from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_TAG = "BF_CE2_ARITH"


def short(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "correct_answer": answer,
        "choices_json": None,
    }


LESSONS = [
    {
        "title": "La soustraction : le manque ou le complément",
        "content": """
<h2>Règle</h2>
<p>La soustraction sert à trouver ce qui <strong>manque</strong> ou le <strong>complément</strong> entre deux nombres.</p>
<p>On peut lire 15 - 9 = 6 : pour aller de 9 à 15, il manque 6.</p>
<h3>Exemple</h3>
<ul>
  <li>12 - 5 = 7</li>
  <li>20 - 13 = 7</li>
  <li>9 + 6 = 15 donc 15 - 9 = 6</li>
</ul>
""".strip(),
        "exercises": [
            short("Calcule : 14 - 8", "6"),
            short("Calcule : 19 - 7", "12"),
            short("Trouve le complément : 11 + ... = 18", "7"),
            short("Calcule : 25 - 9", "16"),
            short("Trouve le manque : ... + 5 = 13", "8"),
            short("Calcule : 30 - 14", "16"),
            short("Calcule : 40 - 22", "18"),
            short("Trouve le complément : 17 + ... = 20", "3"),
            short("Calcule : 50 - 27", "23"),
            short("Calcule : 63 - 38", "25"),
        ],
    },
    {
        "title": "Le nombre mille et les milliers",
        "content": """
<h2>Règle</h2>
<p>Le nombre <strong>mille</strong> s'écrit 1 000. Après mille, on parle des <strong>milliers</strong>.</p>
<p>Dans 3 245 : 3 est le nombre de milliers.</p>
<h3>Exemple</h3>
<ul>
  <li>1 000 = mille</li>
  <li>2 000 = deux mille</li>
  <li>4 500 = quatre mille cinq cents</li>
</ul>
""".strip(),
        "exercises": [
            short("Écris en chiffres : mille", "1000"),
            short("Écris en lettres : 2000", "deux mille"),
            short("Combien de milliers dans 4 321 ?", "4"),
            short("Écris en chiffres : trois mille", "3000"),
            short("Écris en lettres : 1500", "mille cinq cents"),
            short("Quel nombre est plus grand : 999 ou 1000 ?", "1000"),
            short("Complète : 1000 + 200 = ...", "1200"),
            short("Combien de milliers dans 7 045 ?", "7"),
            short("Écris en lettres : 3 010", "trois mille dix"),
            short("Complète : 5 000 - 1 000 = ...", "4000"),
        ],
    },
    {
        "title": "Multiplication à deux chiffres au multiplicateur",
        "content": """
<h2>Règle</h2>
<p>Pour multiplier par un nombre à deux chiffres, on calcule d'abord avec les unités, puis avec les dizaines.</p>
<p>Ensuite on additionne les deux résultats.</p>
<h3>Exemple</h3>
<ul>
  <li>23 x 12 = (23 x 2) + (23 x 10) = 46 + 230 = 276</li>
  <li>14 x 11 = 14 + 140 = 154</li>
</ul>
""".strip(),
        "exercises": [
            short("Calcule : 12 x 11", "132"),
            short("Calcule : 15 x 12", "180"),
            short("Calcule : 21 x 13", "273"),
            short("Calcule : 18 x 14", "252"),
            short("Calcule : 24 x 12", "288"),
            short("Calcule : 30 x 11", "330"),
            short("Calcule : 16 x 15", "240"),
            short("Calcule : 22 x 21", "462"),
            short("Calcule : 13 x 20", "260"),
            short("Calcule : 25 x 11", "275"),
        ],
    },
    {
        "title": "Multiplication avec retenue",
        "content": """
<h2>Règle</h2>
<p>Dans une multiplication, quand le résultat d'une ligne dépasse 9, on écrit l'unité et on garde la <strong>retenue</strong>.</p>
<p>La retenue est ajoutée au calcul suivant.</p>
<h3>Exemple</h3>
<ul>
  <li>27 x 3 : 3 x 7 = 21, j'écris 1 et je retiens 2.</li>
  <li>Puis 3 x 2 = 6, + 2 = 8. Donc 27 x 3 = 81.</li>
</ul>
""".strip(),
        "exercises": [
            short("Calcule : 27 x 3", "81"),
            short("Calcule : 36 x 4", "144"),
            short("Calcule : 48 x 2", "96"),
            short("Calcule : 59 x 3", "177"),
            short("Calcule : 67 x 4", "268"),
            short("Calcule : 75 x 6", "450"),
            short("Calcule : 88 x 5", "440"),
            short("Calcule : 94 x 3", "282"),
            short("Calcule : 39 x 7", "273"),
            short("Calcule : 56 x 8", "448"),
        ],
    },
    {
        "title": "Multiplier par 20, 30, 40",
        "content": """
<h2>Règle</h2>
<p>Multiplier par 20, 30, 40 revient à multiplier par 2, 3, 4 puis par 10.</p>
<p>On peut aussi faire : nombre x 20 = (nombre x 2) x 10.</p>
<h3>Exemple</h3>
<ul>
  <li>7 x 20 = 140</li>
  <li>9 x 30 = 270</li>
  <li>12 x 40 = 480</li>
</ul>
""".strip(),
        "exercises": [
            short("Calcule : 6 x 20", "120"),
            short("Calcule : 8 x 30", "240"),
            short("Calcule : 9 x 40", "360"),
            short("Calcule : 12 x 20", "240"),
            short("Calcule : 15 x 30", "450"),
            short("Calcule : 11 x 40", "440"),
            short("Calcule : 25 x 20", "500"),
            short("Calcule : 14 x 30", "420"),
            short("Calcule : 18 x 40", "720"),
            short("Calcule : 30 x 20", "600"),
        ],
    },
    {
        "title": "Division de nombres terminés par 0",
        "content": """
<h2>Règle</h2>
<p>Pour diviser un nombre terminé par 0, on peut enlever le même nombre de zéros en haut et en bas.</p>
<p>Ensuite on divise les nombres restants.</p>
<h3>Exemple</h3>
<ul>
  <li>80 / 10 = 8</li>
  <li>120 / 20 = 6</li>
  <li>300 / 30 = 10</li>
</ul>
""".strip(),
        "exercises": [
            short("Calcule : 80 / 10", "8"),
            short("Calcule : 120 / 20", "6"),
            short("Calcule : 300 / 30", "10"),
            short("Calcule : 900 / 10", "90"),
            short("Calcule : 700 / 70", "10"),
            short("Calcule : 450 / 10", "45"),
            short("Calcule : 600 / 20", "30"),
            short("Calcule : 840 / 40", "21"),
            short("Calcule : 360 / 30", "12"),
            short("Calcule : 1000 / 100", "10"),
        ],
    },
]


class Command(BaseCommand):
    help = "Force seed CE2 > Arithmétique: purge ciblée puis recréation." 

    @transaction.atomic
    def handle(self, *args, **options):
        level = Level.objects.filter(name__iexact="CE2").order_by("id").first()
        if level is None:
            level = Level.objects.create(name="CE2", order=4, category="PRIMARY")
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

        subjects_qs = Subject.objects.filter(level=level).filter(
            Q(name__iexact="Arithmétique") | Q(name__iexact="Arithmetique")
        )
        lessons_qs = Lesson.objects.filter(subject__in=subjects_qs)
        exercises_qs = Exercise.objects.filter(lesson__in=lessons_qs)

        exercises_qs.delete()
        lessons_qs.delete()
        subjects_qs.delete()

        subject = Subject.objects.create(level=level, name="Arithmétique")

        lessons_created = 0
        exercises_created = 0

        for lesson_data in LESSONS:
            lesson = Lesson.objects.create(
                title=lesson_data["title"],
                content=lesson_data["content"],
                subject=subject,
            )
            lessons_created += 1

            rows = []
            for item in lesson_data["exercises"]:
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=item["type"],
                        question=item["question"],
                        choices_json=item["choices_json"],
                        correct_answer=item["correct_answer"],
                        difficulty=2,
                        curriculum_tag=CURRICULUM_TAG,
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        self.stdout.write(self.style.SUCCESS("CE2 > Arithmétique régénéré avec succès."))
        self.stdout.write(f"Lessons créées: {lessons_created}")
        self.stdout.write(f"Exercises créés: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
