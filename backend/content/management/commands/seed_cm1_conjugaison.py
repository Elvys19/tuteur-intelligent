from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CM1_CONJUGAISON"


LESSONS = [
    {
        "theme": "VERBES_G2_INDICATIF",
        "title": "Les verbes du deuxieme groupe aux temps simples de l indicatif",
        "summary": "Les verbes du deuxieme groupe finissent souvent en -ir et se conjuguent avec -issons a nous.",
        "keywords": ["deuxieme groupe", "indicatif", "terminaisons"],
    },
    {
        "theme": "VERBES_G3_INDICATIF",
        "title": "Les verbes du troisieme groupe aux temps simples de l indicatif",
        "summary": "Les verbes du troisieme groupe ont des conjugaisons variees qu il faut memoriser et pratiquer.",
        "keywords": ["troisieme groupe", "irregulier", "indicatif"],
    },
    {
        "theme": "SUBJONCTIF_PRESENT",
        "title": "L emploi du subjonctif present",
        "summary": "Le subjonctif present exprime souvent le souhait, le doute ou l obligation.",
        "keywords": ["subjonctif", "souhait", "obligation"],
    },
    {
        "theme": "PARTICIPE_PRESENT",
        "title": "Le participe present",
        "summary": "Le participe present se termine souvent en -ant et peut exprimer une action en cours.",
        "keywords": ["participe present", "ant", "action"],
    },
    {
        "theme": "FORME_NEGATIVE",
        "title": "La forme negative",
        "summary": "La forme negative utilise souvent ne ... pas autour du verbe.",
        "keywords": ["negative", "ne pas", "verbe"],
    },
    {
        "theme": "FORME_INTERROGATIVE",
        "title": "La forme interrogative",
        "summary": "La forme interrogative sert a poser une question a l oral ou a l ecrit.",
        "keywords": ["interrogative", "question", "ponctuation"],
    },
    {
        "theme": "FORME_PRONOMINALE",
        "title": "La forme pronominale",
        "summary": "Un verbe pronominal se construit avec un pronom comme me, te, se, nous, vous.",
        "keywords": ["pronominale", "se", "verbe"],
    },
    {
        "theme": "VERBES_CER_GER",
        "title": "Les verbes en CER - GER",
        "summary": "Les verbes en -cer et -ger ont des changements d orthographe selon les personnes.",
        "keywords": ["cer", "ger", "orthographe"],
    },
]


def qcm(question, choices, answer):
    return {
        "type": Exercise.TYPE_QCM,
        "interaction_type": Exercise.TYPE_QCM,
        "question": question,
        "choices_json": choices,
        "correct_answer": answer,
    }


def open_question(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_OPEN,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


def conjugation_activity(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_APPLICATION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


def comprehension(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_COMPREHENSION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


def application(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_APPLICATION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


def build_lesson_content(title, summary, keywords):
    k1, k2, k3 = keywords
    return "\n".join(
        [
            f"<h2 style='color:#0f766e'>{title}</h2>",
            f"<p>Cette lecon CM1 presente la notion: {title}.</p>",
            "<p>Objectif: conjuguer correctement les verbes dans des phrases simples.</p>",
            f"<p>Rappel principal: {summary}</p>",
            f"<p>Mot cle 1: {k1}.</p>",
            f"<p>Mot cle 2: {k2}.</p>",
            f"<p>Mot cle 3: {k3}.</p>",
            "<p>Etape 1: observer la terminaison du verbe et identifier le groupe.</p>",
            "<p>Etape 2: choisir le temps simple de l indicatif adapte a la phrase.</p>",
            "<p>Etape 3: accorder le verbe avec le sujet.</p>",
            "<p>Etape 4: relire la phrase pour verifier la forme correcte.</p>",
            "<p>Erreur frequente: confondre les terminaisons selon la personne.</p>",
            "<p>Astuce: apprendre un exemple modele et le reutiliser.</p>",
            "<p>Application: transformer une phrase affirmative en forme demandee.</p>",
            "<p>Entrainement: conjuguer a je, tu, il/elle, nous, vous, ils/elles.</p>",
            "<p>Resume: je repere, je conjugue, puis je corrige.</p>",
            (
                "<svg width='320' height='200' viewBox='0 0 320 200' xmlns='http://www.w3.org/2000/svg' "
                "style='background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:6px;'>"
                "<rect x='18' y='18' width='284' height='164' rx='10' fill='#dbeafe'/>"
                "<rect x='30' y='34' width='260' height='26' rx='6' fill='#bfdbfe'/>"
                "<rect x='30' y='72' width='80' height='24' rx='6' fill='#fde68a'/>"
                "<rect x='118' y='72' width='80' height='24' rx='6' fill='#fde68a'/>"
                "<rect x='206' y='72' width='80' height='24' rx='6' fill='#fde68a'/>"
                "<rect x='30' y='110' width='260' height='52' rx='8' fill='#bbf7d0'/>"
                "<text x='38' y='51' font-size='12' fill='#0f172a'>Tableau de conjugaison simplifie</text>"
                "<text x='42' y='88' font-size='11' fill='#0f172a'>je</text>"
                "<text x='128' y='88' font-size='11' fill='#0f172a'>nous</text>"
                "<text x='216' y='88' font-size='11' fill='#0f172a'>ils/elles</text>"
                "<text x='42' y='130' font-size='11' fill='#0f172a'>Sujet + verbe correctement conjugue</text>"
                "</svg>"
            ),
        ]
    )


def build_visual_assets():
    return [
        {
            "kind": "illustration",
            "title": "Schema de conjugaison",
            "caption": "Observe le schema et repere la terminaison du verbe.",
            "inline_svg": (
                "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
                "<rect width='320' height='180' fill='#ecfeff'/>"
                "<rect x='24' y='24' width='272' height='132' rx='12' fill='#bfdbfe'/>"
                "<text x='34' y='90' font-size='14' fill='#0f172a'>CM1 - Conjugaison</text>"
                "</svg>"
            ),
        },
        {
            "kind": "table",
            "title": "Tableau des terminaisons",
            "caption": "Lis le tableau puis complete les formes manquantes.",
            "inline_svg": (
                "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
                "<rect width='320' height='180' fill='#f8fafc'/>"
                "<rect x='20' y='20' width='280' height='140' fill='none' stroke='#0f766e' stroke-width='3'/>"
                "<line x1='20' y1='58' x2='300' y2='58' stroke='#334155' stroke-width='2'/>"
                "<line x1='110' y1='20' x2='110' y2='160' stroke='#334155' stroke-width='2'/>"
                "<line x1='205' y1='20' x2='205' y2='160' stroke='#334155' stroke-width='2'/>"
                "<text x='30' y='46' font-size='11' fill='#0f172a'>Sujet</text>"
                "<text x='122' y='46' font-size='11' fill='#0f172a'>Verbe</text>"
                "<text x='216' y='46' font-size='11' fill='#0f172a'>Terminaison</text>"
                "</svg>"
            ),
        },
    ]


def build_exercises(title, keywords):
    k1, k2, k3 = keywords
    return [
        qcm(
            f"QCM: Quel enonce est correct pour '{title}' ?",
            [
                f"Je respecte la regle de {k1} pour conjuguer.",
                "Je garde toujours la meme terminaison.",
                "Je ne regarde jamais le sujet.",
            ],
            f"Je respecte la regle de {k1} pour conjuguer.",
        ),
        open_question(
            f"Question ouverte: Explique simplement la lecon '{title}'.",
            k1,
        ),
        conjugation_activity(
            "Activite de conjugaison: Conjugue le verbe donner au present avec nous.",
            "nous donnons",
        ),
        comprehension(
            "Question de comprehension: Pourquoi faut-il identifier le sujet avant de conjuguer ?",
            "sujet",
        ),
        application(
            "Activite d application: Transforme la phrase 'Il parle.' au pluriel.",
            "ils parlent",
        ),
        qcm(
            "QCM: Quelle etape vient avant la validation finale ?",
            [
                "Relire la phrase complete.",
                "Effacer sans verifier.",
                "Changer de sujet au hasard.",
            ],
            "Relire la phrase complete.",
        ),
        conjugation_activity(
            "Activite de conjugaison: Conjugue finir au present avec je.",
            "je finis",
        ),
        comprehension(
            f"Question de comprehension: Quel indice grammatical est le plus utile: {k2} ou la couleur du cahier ?",
            k2,
        ),
        application(
            "Activite d application: Mets la phrase a la forme negative: 'Nous chantons.'",
            "nous ne chantons pas",
        ),
        open_question(
            f"Question ouverte: Donne un exemple personnel avec {k3}.",
            k3,
        ),
    ]


class Command(BaseCommand):
    help = "Cree ou remplace CM1 > Conjugaison avec 8 lecons et 10 exercices interactifs par lecon."

    @transaction.atomic
    def handle(self, *args, **options):
        level = Level.objects.filter(name__iexact="CM1").order_by("id").first()
        if level is None:
            level = Level.objects.create(name="CM1", order=5, category="PRIMARY")
        else:
            updates = []
            if level.name != "CM1":
                level.name = "CM1"
                updates.append("name")
            if level.category != "PRIMARY":
                level.category = "PRIMARY"
                updates.append("category")
            if updates:
                level.save(update_fields=updates)

        subject = Subject.objects.filter(level=level, name__iexact="Conjugaison").order_by("id").first()
        if subject is None:
            subject = Subject.objects.create(level=level, name="Conjugaison")

        old_lessons = Lesson.objects.filter(subject=subject)
        Exercise.objects.filter(lesson__in=old_lessons).delete()
        old_lessons.delete()

        lessons_created = 0
        exercises_created = 0

        for lesson_data in LESSONS:
            title = lesson_data["title"]
            summary = lesson_data["summary"]
            keywords = lesson_data["keywords"]

            lesson = Lesson.objects.create(
                title=title,
                description=summary,
                content=build_lesson_content(title, summary, keywords),
                visual_assets_json=build_visual_assets(),
                subject=subject,
            )
            lessons_created += 1

            rows = []
            for idx, ex in enumerate(build_exercises(title, keywords), start=1):
                difficulty = 1 if idx <= 3 else (2 if idx <= 7 else 3)
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=ex["type"],
                        interaction_type=ex["interaction_type"],
                        question=ex["question"],
                        choices_json=ex["choices_json"],
                        media_json=None,
                        correct_answer=ex["correct_answer"],
                        difficulty=difficulty,
                        curriculum_tag=f"{CURRICULUM_PREFIX}_{lesson_data['theme']}_Q{idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        self.stdout.write(self.style.SUCCESS("CM1 > Conjugaison mis a jour"))
        self.stdout.write(f"Lecons creees: {lessons_created}")
        self.stdout.write(f"Exercices crees: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
