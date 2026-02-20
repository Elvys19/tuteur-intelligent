from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_TAG = "BF_CE2_ORTHOGRAPHE"


def short(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "correct_answer": answer,
        "choices_json": None,
    }


LESSONS = [
    {
        "title": "Les majuscules : noms propres (personnes, animaux, lieux)",
        "content": """
<h2 style="color:#16a34a">Les majuscules : noms propres (personnes, animaux, lieux)</h2>
<h3 style="color:#0ea5e9">✅ Règle</h3>
<p>On met une <strong>Majuscule</strong> au <strong>Nom propre</strong> : nom de personne, nom d’animal nommé, nom de lieu.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<ul>
  <li><strong>Awa</strong>, <strong>Moussa</strong></li>
  <li><strong>Médor</strong>, <strong>Minou</strong></li>
  <li><strong>Bobo-Dioulasso</strong>, <strong>Ouagadougou</strong>, <strong>Burkina Faso</strong></li>
</ul>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Un <strong>Nom propre</strong> commence toujours par une <strong>Majuscule</strong>.
</div>
""".strip(),
        "exercises": [
            short("Entoure : \"awa habite à ouagadougou.\"", "Awa, Ouagadougou"),
            short("\"moussa joue avec médor.\"", "Moussa joue avec Médor."),
            short("\"nous visitons bobo-dioulasso.\"", "Nous visitons Bobo-Dioulasso."),
            short("\"le burkina faso est un pays.\"", "Le Burkina Faso est un pays."),
            short("\"salif va à banfora.\"", "Salif va à Banfora."),
            short("\"mon chat s’appelle minou.\"", "Mon chat s’appelle Minou."),
            short("\"_____ (Awa) va à _____ (Ouagadougou).\"", "Awa / Ouagadougou"),
            short("\"Mon chien s’appelle _____ (Médor).\"", "Médor"),
            short("\"Abdoul va à Bobo-Dioulasso avec Awa.\"", "3 noms propres"),
            short("Phrase avec un lieu (Ouaga/Bobo/Banfora)", "Je vais à Ouagadougou."),
        ],
    },
    {
        "title": "Les majuscules : début de phrase + Je",
        "content": """
<h2 style="color:#16a34a">Les majuscules : début de phrase + Je</h2>
<h3 style="color:#0ea5e9">✅ Règle</h3>
<p>On met une <strong>Majuscule</strong> au <strong>début de phrase</strong>, après un point, et au pronom <strong>Je</strong>.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<ul>
  <li><strong>Je</strong> lis.</li>
  <li>Il joue. <strong>Je</strong> regarde.</li>
  <li><strong>Je</strong> vais à Bobo-Dioulasso.</li>
</ul>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Au <strong>début de phrase</strong>, mets une majuscule. Le mot <strong>Je</strong> prend toujours une majuscule.
</div>
""".strip(),
        "exercises": [
            short("\"je mange du riz.\"", "Je mange du riz."),
            short("\"il fait chaud. je bois de l’eau.\"", "Il fait chaud. Je bois de l’eau."),
            short("\"awa court. je marche.\"", "Awa court. Je marche."),
            short("\"moussa lit un livre. je regarde.\"", "Moussa lit un livre. Je regarde."),
            short("\"je vais à bobo-dioulasso.\"", "Je vais à Bobo-Dioulasso."),
            short("\"nous jouons. je gagne.\"", "Nous jouons. Je gagne."),
            short("\"il dort. elle lit.\"", "Il dort. Elle lit."),
            short("\"je vais à l’école je reviens vite\"", "Je vais à l’école. Je reviens vite."),
            short("\"je suis content je chante\"", "Je suis content. Je chante."),
            short("2 phrases \"Je…\" puis prénom", "Je lis une histoire. Awa écoute."),
        ],
    },
]


class Command(BaseCommand):
    help = "Force seed CE2 > Orthographe: purge ciblée puis recréation."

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

        subjects_qs = Subject.objects.filter(level=level, name__iexact="Orthographe")
        lessons_qs = Lesson.objects.filter(subject__in=subjects_qs)
        exercises_qs = Exercise.objects.filter(lesson__in=lessons_qs)

        exercises_qs.delete()
        lessons_qs.delete()
        subjects_qs.delete()

        subject = Subject.objects.create(level=level, name="Orthographe")

        nb_lecons_creees = 0
        nb_exercices_crees = 0

        for lesson_data in LESSONS:
            lesson = Lesson.objects.create(
                title=lesson_data["title"],
                content=lesson_data["content"],
                subject=subject,
            )
            nb_lecons_creees += 1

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
            nb_exercices_crees += len(rows)

        self.stdout.write(self.style.SUCCESS("CE2 > Orthographe régénéré avec succès."))
        self.stdout.write(f"nb_lecons_creees={nb_lecons_creees}")
        self.stdout.write(f"nb_exercices_crees={nb_exercices_crees}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
