from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_TAG = "BF_CE2_EXPRESSION_ORALE"


def short(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "correct_answer": answer,
        "choices_json": None,
    }


LESSONS = [
    {
        "title": "L’emploi de hier, aujourd’hui, demain",
        "content": """
<h2 style="color:#16a34a">L’emploi de <strong>hier</strong>, <strong>aujourd’hui</strong>, <strong>demain</strong></h2>
<p>Ces mots donnent le temps de l’action.</p>
<h3 style="color:#0ea5e9">✅ Règle</h3>
<ul>
  <li><strong>hier</strong> = passé</li>
  <li><strong>aujourd’hui</strong> = présent</li>
  <li><strong>demain</strong> = futur</li>
</ul>
<h3 style="color:#f97316">✅ Exemples</h3>
<ul>
  <li>Hier, je suis allé à l’école.</li>
  <li>Aujourd’hui, je lis ma leçon.</li>
  <li>Demain, je jouerai au ballon.</li>
</ul>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Regarde le mot de temps pour savoir si la phrase parle du passé, du présent ou du futur.
</div>
""".strip(),
        "exercises": [
            short("____ je suis allé à l’école.", "hier"),
            short("____ je vais jouer.", "demain"),
            short("____ je mange du riz.", "aujourd’hui"),
            short("Dire passé/présent/futur : “Demain, nous irons au marché.”", "futur"),
            short("“Hier, il a dormi tôt.”", "passé"),
            short("“Aujourd’hui, elle lit.”", "présent"),
            short("“____, j’ai perdu mon cahier.”", "hier"),
            short("“____, je ferai mes devoirs.”", "demain"),
            short("Phrase avec “hier”.", "Hier, nous avons chanté."),
            short("Phrase avec “demain”.", "Demain, j’irai à l’école."),
        ],
    },
    {
        "title": "L’impératif affirmatif",
        "content": """
<h2 style="color:#16a34a">L’impératif affirmatif</h2>
<p>L’impératif sert à donner un ordre ou un conseil.</p>
<h3 style="color:#0ea5e9">✅ Règle</h3>
<p>On utilise surtout les formes : <strong>tu</strong>, <strong>nous</strong>, <strong>vous</strong>.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<ul>
  <li>Écoute le maître.</li>
  <li>Allons au tableau.</li>
  <li>Fermez la porte.</li>
</ul>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Impératif affirmatif = ordre/conseil sans “ne...pas”.
</div>
""".strip(),
        "exercises": [
            short("“Tu écoutes le maître.”", "Écoute le maître."),
            short("“Vous fermez la porte.”", "Fermez la porte."),
            short("“Nous allons au tableau.”", "Allons au tableau."),
            short("“Tu lis la phrase.”", "Lis la phrase."),
            short("“Vous écrivez votre nom.”", "Écrivez votre nom."),
            short("(venir, vous)", "Venez ici !"),
            short("(prendre, tu)", "Prends ton cahier !"),
            short("(jouer, nous)", "Jouons ensemble !"),
            short("Conseil à un ami", "Travaille bien !"),
            short("Ordre à la classe", "Levez-vous !"),
        ],
    },
    {
        "title": "L’impératif négatif",
        "content": """
<h2 style="color:#16a34a">L’impératif négatif</h2>
<p>Pour interdire, on utilise : <strong>ne + verbe + pas</strong>.</p>
<h3 style="color:#0ea5e9">✅ Règle</h3>
<p>La négation encadre le verbe : ne ... pas.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<ul>
  <li>Ne parle pas !</li>
  <li>N’écris pas !</li>
  <li>Ne courez pas !</li>
</ul>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Impératif négatif = interdiction avec <strong>ne...pas</strong>.
</div>
""".strip(),
        "exercises": [
            short("“Parle !”", "Ne parle pas !"),
            short("“Écris !”", "N’écris pas !"),
            short("“Allez !”", "N’allez pas !"),
            short("“Jouons !”", "Ne jouons pas !"),
            short("(tu/faire)", "Ne fais pas du bruit !"),
            short("(vous/courir)", "Ne courez pas dans la classe !"),
            short("(nous/crier)", "Ne crions pas !"),
            short("Interdiction maison", "Ne joue pas avec le feu !"),
            short("Interdiction école", "Ne bavardez pas en classe !"),
            short("“(Ne parle pas / Ne parles pas)”", "Ne parle pas"),
        ],
    },
    {
        "title": "L’emploi de en + participe présent",
        "content": """
<h2 style="color:#16a34a">L’emploi de <strong>en + participe présent</strong></h2>
<p>On exprime la manière de faire une action avec <strong>en + verbe en -ant</strong>.</p>
<h3 style="color:#0ea5e9">✅ Règle</h3>
<p><strong>en</strong> + radical du verbe + <strong>-ant</strong>.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<ul>
  <li>Il tombe en courant.</li>
  <li>Je ris en parlant.</li>
  <li>Elle apprend en lisant.</li>
</ul>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Avec <strong>en + -ant</strong>, on dit comment l’action se fait.
</div>
""".strip(),
        "exercises": [
            short("Il chante ____ (danser).", "en dansant"),
            short("Elle apprend ____ (lire).", "en lisant"),
            short("Je me suis sali ____ (jouer).", "en jouant"),
            short("Il est arrivé ____ (courir).", "en courant"),
            short("Nous travaillons ____ (écouter).", "en écoutant"),
            short("“Il court et il tombe.”", "Il tombe en courant."),
            short("“Je parle et je ris.”", "Je ris en parlant."),
            short("“en ____ant” (marcher)", "en marchant"),
            short("Phrase avec “en mangeant”", "Je parle en mangeant."),
            short("Phrase avec “en écrivant”", "Il apprend en écrivant."),
        ],
    },
    {
        "title": "L’emploi de une fois et souvent",
        "content": """
<h2 style="color:#16a34a">L’emploi de <strong>une fois</strong> et <strong>souvent</strong></h2>
<p>Ces mots indiquent la fréquence d’une action.</p>
<h3 style="color:#0ea5e9">✅ Règle</h3>
<ul>
  <li><strong>souvent</strong> = action fréquente</li>
  <li><strong>une fois</strong> = action rare (une seule fois)</li>
</ul>
<h3 style="color:#f97316">✅ Exemples</h3>
<ul>
  <li>Je joue souvent au ballon.</li>
  <li>Je suis allé une fois au zoo.</li>
</ul>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
<strong>souvent</strong> = plusieurs fois ; <strong>une fois</strong> = une seule fois.
</div>
""".strip(),
        "exercises": [
            short("Je mange ____ du tô.", "souvent"),
            short("Il a vu ce film ____ .", "une fois"),
            short("Ajoute “souvent” : “Je joue au ballon.”", "Je joue souvent au ballon."),
            short("Ajoute “une fois” : “Je suis allé au zoo.”", "Je suis allé une fois au zoo."),
            short("rare/fréquent : “Elle vient souvent.”", "fréquent"),
            short("rare/fréquent : “Il est venu une fois.”", "rare"),
            short("“chaque semaine”", "souvent"),
            short("“hier”", "une fois"),
            short("Phrase avec “souvent”", "Nous révisons souvent."),
            short("Phrase avec “une fois”", "Je l’ai vu une fois."),
        ],
    },
]


class Command(BaseCommand):
    help = "Force seed CE2 > Expression orale: purge ciblee puis recreation."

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

        subjects_qs = Subject.objects.filter(level=level, name__iexact="Expression orale")
        lessons_qs = Lesson.objects.filter(subject__in=subjects_qs)
        exercises_qs = Exercise.objects.filter(lesson__in=lessons_qs)

        exercises_qs.delete()
        lessons_qs.delete()
        subjects_qs.delete()

        subject = Subject.objects.create(level=level, name="Expression orale")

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

        self.stdout.write(self.style.SUCCESS("CE2 > Expression orale regenere avec succes."))
        self.stdout.write(f"nb_lecons_creees={nb_lecons_creees}")
        self.stdout.write(f"nb_exercices_crees={nb_exercices_crees}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
