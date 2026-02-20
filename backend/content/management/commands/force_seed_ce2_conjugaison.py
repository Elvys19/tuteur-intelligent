from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject

CURRICULUM_TAG = "BF_CE2_CONJUGAISON"


def short(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "correct_answer": answer,
        "choices_json": None,
    }


LESSONS = [
    {
        "title": "Le verbe aller au présent de l'indicatif",
        "content": """
<h2 style="color:#16a34a">Le verbe aller au présent de l'indicatif</h2>
<p>Le <strong>présent</strong> parle d’une action qui se passe <strong>maintenant</strong>.</p>
<h3 style="color:#0ea5e9">Conjugaison de aller au présent</h3>
<ul>
  <li>je vais</li>
  <li>tu vas</li>
  <li>il/elle/on va</li>
  <li>nous allons</li>
  <li>vous allez</li>
  <li>ils/elles vont</li>
</ul>
<p><strong style="color:#f97316">À retenir :</strong> le verbe change selon le sujet.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Le présent sert à dire ce qui se passe maintenant.
</div>
""".strip(),
        "exercises": [
            short("Je ____ à l’école.", "vais"),
            short("Tu ____ au marché.", "vas"),
            short("Il ____ vite.", "va"),
            short("Nous ____ au stade.", "allons"),
            short("Vous ____ à la maison.", "allez"),
            short("Elles ____ au village.", "vont"),
            short("On (va/vont) jouer.", "va"),
            short("Je (aller) au cinéma.", "vais"),
            short("Nous (aller) à la bibliothèque.", "allons"),
            short("Phrase avec “vous allez”.", "Vous allez à la maison."),
        ],
    },
    {
        "title": "Les verbes avoir et être au passé composé de l'indicatif",
        "content": """
<h2 style="color:#16a34a">Les verbes avoir et être au passé composé de l'indicatif</h2>
<p>Le <strong>passé composé</strong> se forme avec <strong>avoir ou être</strong> au présent + participe passé.</p>
<h3 style="color:#0ea5e9">Exemples utiles</h3>
<ul>
  <li>avoir : j’ai eu, tu as eu, il a eu, nous avons eu, vous avez eu, ils ont eu</li>
  <li>être : j’ai été, tu as été, il a été, nous avons été, vous avez été, ils ont été</li>
</ul>
<p><strong style="color:#f97316">Règle :</strong> auxiliaire + participe passé.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Le passé composé parle d’une action terminée.
</div>
""".strip(),
        "exercises": [
            short("J’____ ____ (avoir) peur.", "ai eu"),
            short("Tu ____ ____ (être) content.", "as été"),
            short("Nous ____ ____ (avoir) un cadeau.", "avons eu"),
            short("Vous ____ ____ (être) en classe.", "avez été"),
            short("Elles ____ ____ (avoir) faim.", "ont eu"),
            short("Il ____ ____ (être) malade.", "a été"),
            short("“J’ai un stylo.” ->", "J’ai eu un stylo."),
            short("“Nous sommes à l’école.” ->", "Nous avons été à l’école."),
            short("Tu (avoir) 10 ans.", "Tu as eu 10 ans."),
            short("Ils (être) calmes.", "Ils ont été calmes."),
        ],
    },
    {
        "title": "Le verbe aller au passé composé de l'indicatif",
        "content": """
<h2 style="color:#16a34a">Le verbe aller au passé composé de l'indicatif</h2>
<p>Le verbe <strong>aller</strong> se conjugue avec <strong>être</strong> au passé composé.</p>
<h3 style="color:#0ea5e9">Forme de base</h3>
<p>je suis allé(e), tu es allé(e), il est allé, nous sommes allé(e)s, vous êtes allé(e)(s), elles sont allées</p>
<p><strong style="color:#f97316">À retenir :</strong> on peut faire l’accord avec le sujet.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Avec <strong>aller</strong>, on utilise <strong>être</strong> et on fait attention à l’accord.
</div>
""".strip(),
        "exercises": [
            short("Je ____ ____ au marché.", "suis allé(e)"),
            short("Tu ____ ____ à l’école.", "es allé(e)"),
            short("Il ____ ____ au stade.", "est allé"),
            short("Nous ____ ____ au cinéma.", "sommes allé(e)s"),
            short("Vous ____ ____ au village.", "êtes allé(e)(s)"),
            short("Elles ____ ____ à la maison.", "sont allées"),
            short("“Je vais au parc.” ->", "Je suis allé(e) au parc."),
            short("“Nous allons à Bobo.” ->", "Nous sommes allé(e)s à Bobo."),
            short("Phrase avec “elles sont allées”.", "Elles sont allées au village."),
            short("Il (a allé / est allé)", "est allé"),
        ],
    },
    {
        "title": "Les verbes avoir et être au futur simple de l'indicatif",
        "content": """
<h2 style="color:#16a34a">Les verbes avoir et être au futur simple de l'indicatif</h2>
<p>Le <strong>futur simple</strong> parle de ce qui va se passer <strong>plus tard</strong>.</p>
<h3 style="color:#0ea5e9">Conjugaison utile</h3>
<ul>
  <li>avoir : j’aurai, tu auras, il aura, nous aurons, vous aurez, ils auront</li>
  <li>être : je serai, tu seras, il sera, nous serons, vous serez, ils seront</li>
</ul>
<p><strong style="color:#f97316">À retenir :</strong> demain, la semaine prochaine, plus tard.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Le futur simple sert à parler d’une action qui n’a pas encore eu lieu.
</div>
""".strip(),
        "exercises": [
            short("j’____ un ballon.", "aurai"),
            short("tu ____ en retard.", "seras"),
            short("il ____ un cahier.", "aura"),
            short("nous ____ contents.", "serons"),
            short("vous ____ un devoir.", "aurez"),
            short("elles ____ à la maison.", "seront"),
            short("“J’ai faim.” ->", "J’aurai faim."),
            short("“Nous sommes en classe.” ->", "Nous serons en classe."),
            short("Phrase avec “vous aurez”.", "Vous aurez un devoir."),
            short("Ils (seront / sont) prêts demain.", "seront"),
        ],
    },
    {
        "title": "Le verbe aller au futur simple de l'indicatif",
        "content": """
<h2 style="color:#16a34a">Le verbe aller au futur simple de l'indicatif</h2>
<p>Au futur simple, le verbe aller utilise le radical <strong>ir-</strong>.</p>
<h3 style="color:#0ea5e9">Conjugaison</h3>
<ul>
  <li>j’irai</li>
  <li>tu iras</li>
  <li>il ira</li>
  <li>nous irons</li>
  <li>vous irez</li>
  <li>ils iront</li>
</ul>
<p><strong style="color:#f97316">Règle :</strong> ir- + terminaison du futur.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Pour <strong>aller</strong> au futur, pense à <strong>ir-</strong>.
</div>
""".strip(),
        "exercises": [
            short("j’____ au marché.", "irai"),
            short("tu ____ à l’école.", "iras"),
            short("il ____ au stade.", "ira"),
            short("nous ____ au parc.", "irons"),
            short("vous ____ à la maison.", "irez"),
            short("elles ____ au village.", "iront"),
            short("“Je vais au cinéma.” ->", "J’irai au cinéma."),
            short("“Nous allons jouer.” ->", "Nous irons jouer."),
            short("Phrase avec “ils iront”.", "Ils iront au parc."),
            short("Vous (irez/allez) demain.", "irez"),
        ],
    },
    {
        "title": "Le verbe dormir à l'imparfait et au futur simple",
        "content": """
<h2 style="color:#16a34a">Le verbe dormir à l'imparfait et au futur simple</h2>
<p>À l’<strong>imparfait</strong>, on parle d’une habitude dans le passé. Au <strong>futur</strong>, on parle de plus tard.</p>
<h3 style="color:#0ea5e9">Imparfait</h3>
<p>je dormais, tu dormais, il dormait, nous dormions, vous dormiez, ils dormaient</p>
<h3 style="color:#0ea5e9">Futur simple</h3>
<p>je dormirai, tu dormiras, il dormira, nous dormirons, vous dormirez, ils dormiront</p>
<p><strong style="color:#f97316">À retenir :</strong> imparfait = habitude passée.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Imparfait : avant, souvent. Futur : après, plus tard.
</div>
""".strip(),
        "exercises": [
            short("je ____ (imp)", "dormais"),
            short("tu ____", "dormais"),
            short("nous ____", "dormions"),
            short("vous ____", "dormiez"),
            short("ils ____", "dormaient"),
            short("je ____ (fut)", "dormirai"),
            short("tu ____", "dormiras"),
            short("nous ____", "dormirons"),
            short("“Il dort.” ->", "Il dormait."),
            short("“Elle dort.” ->", "Elle dormira."),
        ],
    },
    {
        "title": "Le verbe vouloir au présent et au passé composé",
        "content": """
<h2 style="color:#16a34a">Le verbe vouloir au présent et au passé composé</h2>
<h3 style="color:#0ea5e9">Présent</h3>
<p>je veux, tu veux, il veut, nous voulons, vous voulez, ils veulent</p>
<h3 style="color:#0ea5e9">Passé composé</h3>
<p>j’ai voulu, tu as voulu, il a voulu, nous avons voulu, vous avez voulu, ils ont voulu</p>
<p><strong style="color:#f97316">Règle :</strong> passé composé = avoir + voulu.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Attention aux formes : <strong>voulons</strong>, <strong>voulez</strong>, <strong>veulent</strong>.
</div>
""".strip(),
        "exercises": [
            short("je ____", "veux"),
            short("tu ____", "veux"),
            short("nous ____", "voulons"),
            short("vous ____", "voulez"),
            short("ils ____", "veulent"),
            short("j’____ ____", "ai voulu"),
            short("tu ____ ____", "as voulu"),
            short("nous ____ ____", "avons voulu"),
            short("“Il veut manger.” ->", "Il a voulu manger."),
            short("“Ils ont voulu venir.” ->", "Ils veulent venir."),
        ],
    },
    {
        "title": "Le verbe vouloir à l'imparfait et au futur simple",
        "content": """
<h2 style="color:#16a34a">Le verbe vouloir à l'imparfait et au futur simple</h2>
<h3 style="color:#0ea5e9">Imparfait</h3>
<p>je voulais, tu voulais, il voulait, nous voulions, vous vouliez, ils voulaient</p>
<h3 style="color:#0ea5e9">Futur simple</h3>
<p>je voudrai, tu voudras, il voudra, nous voudrons, vous voudrez, ils voudront</p>
<p><strong style="color:#f97316">À retenir :</strong> au futur, le radical est <strong>voudr-</strong>.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Imparfait = avant. Futur = après.
</div>
""".strip(),
        "exercises": [
            short("je ____ (imp)", "voulais"),
            short("tu ____", "voulais"),
            short("nous ____", "voulions"),
            short("vous ____", "vouliez"),
            short("ils ____", "voulaient"),
            short("je ____ (fut)", "voudrai"),
            short("tu ____", "voudras"),
            short("nous ____", "voudrons"),
            short("“Elle veut partir.” ->", "Elle voulait partir."),
            short("“Il veut apprendre.” ->", "Il voudra apprendre."),
        ],
    },
]


class Command(BaseCommand):
    help = "Purge CE2/Conjugaison puis recrée 8 leçons et 10 exercices par leçon."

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
            if level.order != 4:
                level.order = 4
                updates.append("order")
            if level.category != "PRIMARY":
                level.category = "PRIMARY"
                updates.append("category")
            if updates:
                level.save(update_fields=updates)

        subjects_qs = Subject.objects.filter(level=level, name__iexact="Conjugaison")
        lessons_qs = Lesson.objects.filter(subject__in=subjects_qs)
        Exercise.objects.filter(lesson__in=lessons_qs).delete()
        lessons_qs.delete()
        subjects_qs.delete()

        subject = Subject.objects.create(level=level, name="Conjugaison")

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
            for idx, item in enumerate(lesson_data["exercises"], start=1):
                difficulty = 2 if idx <= 6 else 3
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=item["type"],
                        question=item["question"],
                        choices_json=item["choices_json"],
                        correct_answer=item["correct_answer"],
                        difficulty=difficulty,
                        curriculum_tag=CURRICULUM_TAG,
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            nb_exercices_crees += len(rows)

        self.stdout.write(self.style.SUCCESS("CE2 > Conjugaison régénéré avec succès."))
        self.stdout.write(f"nb_lecons_creees={nb_lecons_creees}")
        self.stdout.write(f"nb_exercices_crees={nb_exercices_crees}")
