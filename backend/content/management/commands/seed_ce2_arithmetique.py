from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


def short(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


def qcm(question, choices, answer):
    return {
        "type": Exercise.TYPE_QCM,
        "question": question,
        "choices_json": choices,
        "correct_answer": answer,
    }


LESSONS = [
    {
        "code": "A1",
        "title": "La soustraction : le manque ou le complément",
        "content": """
<h2 style="color:#0f766e">La soustraction : le manque ou le complément</h2>
<p>En <strong style="color:#f97316">soustraction</strong>, on cherche ce qu’il faut enlever ou ce qu’il manque pour arriver à un nombre.</p>
<p><strong style="color:#2563eb">Le manque</strong> : “J’ai 18 billes, j’en perds 7. Combien il reste ?” → on fait <strong>18 − 7</strong>.</p>
<p><strong style="color:#2563eb">Le complément</strong> : “De 9 à 15, combien faut-il ajouter ?” → on cherche le nombre qui complète 9 pour arriver à 15.</p>
<ul>
  <li><strong style="color:#f97316">Astuce</strong> : tu peux avancer sur une droite graduée pour trouver le complément.</li>
  <li><strong style="color:#f97316">Vérification</strong> : si 15 − 9 = 6, alors 9 + 6 = 15.</li>
</ul>
<p><strong style="color:#0f766e">À retenir</strong> : soustraire, c’est trouver le <em>reste</em> ou le <em>nombre manquant</em>.</p>
""".strip(),
        "exercises": [
            short("18 − 9 = ?", "9"),
            short("23 − 7 = ?", "16"),
            short("40 − 15 = ?", "25"),
            qcm("15 − 6 = ?", ["7", "8", "9", "10"], "9"),
            qcm("Complément de 9 pour faire 14 ?", ["3", "4", "5", "6"], "5"),
            short("Complément de 12 pour faire 20 ?", "8"),
            qcm("30 − 17 = ?", ["11", "12", "13", "14"], "13"),
            short("J’ai 25 billes, j’en perds 8. Reste ?", "17"),
            short("Il manque combien pour passer de 16 à 30 ?", "14"),
            qcm("Si 19 − 4 = 15 alors 15 + 4 = ?", ["19", "20", "21", "18"], "19"),
        ],
    },
    {
        "code": "A2",
        "title": "Le nombre mille et les milliers",
        "content": """
<h2 style="color:#0f766e">Le nombre mille et les milliers</h2>
<p>Le nombre <strong style="color:#f97316">1000</strong> se lit <strong>mille</strong>. Après 999, on arrive à 1000.</p>
<p>Pour bien lire un nombre, on regarde les positions : <strong style="color:#2563eb">unités, dizaines, centaines, milliers</strong>.</p>
<p>Exemple : <strong>1 245</strong> = 1 millier, 2 centaines, 4 dizaines, 5 unités.</p>
<ul>
  <li><strong style="color:#f97316">Attention</strong> : on met souvent un espace : 2 500.</li>
  <li><strong style="color:#2563eb">Astuce</strong> : “le chiffre des milliers” est le premier chiffre à gauche.</li>
</ul>
<p><strong style="color:#0f766e">À retenir</strong> : le chiffre des milliers indique combien de “mille” il y a.</p>
""".strip(),
        "exercises": [
            short("Écris en chiffres : “mille deux cents”", "1200"),
            short("Écris en lettres : 1 450", "mille quatre cent cinquante"),
            qcm(
                "2 005 se lit…",
                ["deux mille cinq", "deux cents cinq", "deux mille cinquante", "deux mille cinq cents"],
                "deux mille cinq",
            ),
            short("Dans 3 241, chiffre des milliers = ?", "3"),
            short("Dans 8 090, chiffre des centaines = ?", "0"),
            qcm("Le plus grand ?", ["1 999", "2 001", "1 910", "1 909"], "2 001"),
            short("1 000 + 300 + 20 + 4 = ?", "1324"),
            short("Décompose 4 506", "4000 + 500 + 0 + 6"),
            qcm("5 milliers = …", ["500", "5 000", "50 000", "5 00"], "5 000"),
            short("Ordre croissant : 1 120 ; 1 102 ; 1 210", "1 102, 1 120, 1 210"),
        ],
    },
    {
        "code": "A3",
        "title": "La multiplication avec deux chiffres au multiplicateur",
        "content": """
<h2 style="color:#0f766e">Multiplier avec un multiplicateur à 2 chiffres</h2>
<p>Quand on multiplie par un nombre à <strong style="color:#f97316">deux chiffres</strong> (ex: 12, 23), on avance par étapes.</p>
<p><strong style="color:#2563eb">Méthode</strong> : on multiplie d’abord par les unités, puis par les dizaines, et on additionne.</p>
<p>Exemple : 34 × 12 = (34 × 2) + (34 × 10) = 68 + 340 = <strong>408</strong>.</p>
<ul>
  <li><strong style="color:#f97316">Astuce</strong> : multiplier par 10, c’est ajouter un zéro.</li>
  <li><strong style="color:#2563eb">Vérifie</strong> : le résultat doit être plus grand que le nombre de départ.</li>
</ul>
<p><strong style="color:#0f766e">À retenir</strong> : unités puis dizaines, puis on additionne.</p>
""".strip(),
        "exercises": [
            short("24 × 12 = ?", "288"),
            short("15 × 13 = ?", "195"),
            qcm("32 × 11 = ?", ["352", "342", "362", "332"], "352"),
            short("18 × 21 = ?", "378"),
            short("14 × 30 = ?", "420"),
            qcm("25 × 12 = ?", ["300", "250", "320", "280"], "300"),
            short("40 × 15 = ?", "600"),
            short("33 × 10 = ?", "330"),
            qcm("19 × 12 = ?", ["228", "218", "238", "248"], "228"),
            short("27 × 20 = ?", "540"),
        ],
    },
    {
        "code": "A4",
        "title": "La multiplication par 20, 30, 40",
        "content": """
<h2 style="color:#0f766e">Multiplier par 20, 30, 40</h2>
<p>Pour multiplier par <strong style="color:#f97316">20</strong>, on multiplie par 2 puis on ajoute un zéro.</p>
<p>Exemple : 14 × 20 = (14 × 2) × 10 = 28 × 10 = <strong>280</strong>.</p>
<p>Pour ×30 : multiplier par 3 puis ajouter un zéro. Pour ×40 : multiplier par 4 puis ajouter un zéro.</p>
<ul>
  <li><strong style="color:#2563eb">Astuce</strong> : “ajouter un zéro” = multiplier par 10.</li>
  <li><strong style="color:#f97316">Vérifie</strong> : le résultat finit toujours par 0.</li>
</ul>
<p><strong style="color:#0f766e">À retenir</strong> : (nombre × 2/3/4) puis ×10.</p>
""".strip(),
        "exercises": [
            short("12 × 20 = ?", "240"),
            short("15 × 30 = ?", "450"),
            short("7 × 40 = ?", "280"),
            qcm("9 × 20 = ?", ["180", "190", "200", "210"], "180"),
            qcm("6 × 30 = ?", ["120", "150", "180", "210"], "180"),
            short("11 × 40 = ?", "440"),
            short("25 × 20 = ?", "500"),
            qcm("13 × 30 = ?", ["360", "390", "420", "450"], "390"),
            short("18 × 40 = ?", "720"),
            short("4 × 20 + 3 × 30 = ?", "170"),
        ],
    },
    {
        "code": "A5",
        "title": "La division des nombres entiers terminés par 0",
        "content": """
<h2 style="color:#0f766e">Diviser des nombres terminés par 0</h2>
<p>Quand un nombre finit par <strong style="color:#f97316">0</strong>, on peut simplifier la division.</p>
<p>Exemple : 120 ÷ 10 = 12 (on enlève un zéro).</p>
<p>Exemple : 300 ÷ 30 = 10, car 300/30 = 30/3 = 10.</p>
<ul>
  <li><strong style="color:#2563eb">Règle</strong> : ÷10 → enlever 1 zéro.</li>
  <li><strong style="color:#2563eb">Règle</strong> : ÷100 → enlever 2 zéros.</li>
</ul>
<p><strong style="color:#f97316">Attention</strong> : on enlève le même nombre de zéros en haut et en bas.</p>
""".strip(),
        "exercises": [
            short("150 ÷ 10 = ?", "15"),
            short("700 ÷ 10 = ?", "70"),
            short("800 ÷ 100 = ?", "8"),
            qcm("360 ÷ 30 = ?", ["10", "11", "12", "13"], "12"),
            short("500 ÷ 50 = ?", "10"),
            qcm("240 ÷ 20 = ?", ["10", "11", "12", "13"], "12"),
            short("900 ÷ 30 = ?", "30"),
            short("600 ÷ 200 = ?", "3"),
            qcm("1 000 ÷ 100 = ?", ["1", "5", "10", "100"], "10"),
            short("420 ÷ 10 = ?", "42"),
        ],
    },
]


class Command(BaseCommand):
    help = "Remplace complètement CE2/Arithmétique par 5 leçons et 50 exercices."

    @transaction.atomic
    def handle(self, *args, **options):
        level, _ = Level.objects.get_or_create(
            name="CE2",
            defaults={"order": 4, "category": "PRIMARY"},
        )
        updates = []
        if getattr(level, "category", None) != "PRIMARY":
            level.category = "PRIMARY"
            updates.append("category")
        if updates:
            level.save(update_fields=updates)

        subject, _ = Subject.objects.get_or_create(level=level, name="Arithmétique")

        lessons_qs = Lesson.objects.filter(subject=subject)
        Exercise.objects.filter(lesson__in=lessons_qs).delete()
        lessons_qs.delete()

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
            for idx, ex in enumerate(lesson_data["exercises"], start=1):
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=ex["type"],
                        question=ex["question"],
                        choices_json=ex["choices_json"],
                        correct_answer=ex["correct_answer"],
                        difficulty=2 if idx <= 6 else 3,
                        curriculum_tag=f"BF_CE2_ARITH_{lesson_data['code']}_Q{idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        self.stdout.write(self.style.SUCCESS("CE2 Arithmétique: lessons=5 exercises=50"))
        self.stdout.write(f"Summary: lessons_created={lessons_created} exercises_created={exercises_created}")
        self.stdout.write(f"IDs: level_id={level.id} subject_id={subject.id}")
