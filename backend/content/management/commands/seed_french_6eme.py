from django.core.management.base import BaseCommand
from django.core.management.base import CommandError
from django.db import transaction
from django.db import connection
from django.db.utils import OperationalError, ProgrammingError

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_6EME_FRANCAIS"

LESSON_TITLES = [
    "Explication de texte : La case de mon pere (L enfant noir - Camara Laye)",
    "Explication de texte : Comment contracte-t-on le SIDA",
    "Grammaire : Expansion du groupe nominal",
    "Conjugaison : Valeurs du present de l indicatif",
    "Orthographe : Accord de l adjectif qualificatif",
    "Vocabulaire : Objets et cadres (lieux)",
    "Grammaire : Expansion du groupe verbal",
    "Conjugaison : Valeurs de l imparfait",
    "Vocabulaire : Antonymie",
    "Expression ecrite",
    "Discours direct / indirect",
    "Forme pronominale",
    "Orthographe : c est / ses / s est / ces",
    "Vocabulaire du conte + indicateurs spatio-temporels + resume",
    "Types de phrases",
    "Orthographe : ce / se / ceux",
    "Dialogue (explication texte)",
    "Phrase simple / complexe",
    "Temps du discours direct",
    "Synonymie",
    "Ponctuation du dialogue",
    "Synonymes de dire",
    "Transformation passive",
    "Present de l indicatif (valeurs approfondies)",
    "Production d un dialogue",
]


def lesson_svg(title):
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#ecfeff'/>"
        "<rect x='24' y='24' width='272' height='132' rx='12' fill='#bfdbfe'/>"
        "<rect x='36' y='42' width='248' height='24' rx='8' fill='#a7f3d0'/>"
        "<rect x='36' y='80' width='248' height='16' rx='6' fill='#fde68a'/>"
        f"<text x='44' y='58' font-size='11' fill='#0f172a'>{title[:34]}</text>"
        "<text x='44' y='93' font-size='10' fill='#0f172a'>Francais 6eme</text>"
        "</svg>"
    )


def exercise_svg(kind):
    palette = {
        "qcm": "#bfdbfe",
        "open": "#bbf7d0",
        "analyse": "#fde68a",
        "application": "#fecaca",
        "create": "#ddd6fe",
        "drawing": "#fcd34d",
    }
    color = palette.get(kind, "#bfdbfe")
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 240 120'>"
        "<rect width='240' height='120' fill='#f8fafc'/>"
        f"<rect x='16' y='16' width='208' height='88' rx='10' fill='{color}'/>"
        "<line x1='28' y1='46' x2='210' y2='46' stroke='#334155' stroke-width='2'/>"
        "<line x1='28' y1='68' x2='170' y2='68' stroke='#334155' stroke-width='2'/>"
        "</svg>"
    )


def build_content(title):
    lines = [
        f"<h2 style='color:#0f766e'>{title}</h2>",
        "<p>Introduction simple: cette lecon de francais 6eme avance pas a pas.</p>",
        f"<p>Definition claire: la notion centrale de cette seance est '{title}'.</p>",
        "<p>Explication detaillee 1: on commence par lire, observer et comprendre les mots importants.</p>",
        "<p>Explication detaillee 2: on relie les mots a la situation de communication.</p>",
        "<p>Explication detaillee 3: on repere les indices dans la phrase ou le texte.</p>",
        "<p>Regle principale 1: chaque reponse doit s appuyer sur une preuve du texte.</p>",
        "<p>Regle principale 2: on garde une phrase correcte et bien ponctuee.</p>",
        "<p>Regle principale 3: on choisit un vocabulaire simple mais precis.</p>",
        "<p>Exception 1: certains mots changent de sens selon le contexte.</p>",
        "<p>Exception 2: certaines formes se ressemblent mais n ont pas la meme fonction.</p>",
        "<p>Methode pour reconnaitre 1: lire la phrase complete avant de decider.</p>",
        "<p>Methode pour reconnaitre 2: souligner sujet, verbe et complements.</p>",
        "<p>Methode pour reconnaitre 3: verifier l accord et le temps du verbe.</p>",
        "<p>Methode pour utiliser 1: produire une phrase simple puis l enrichir.</p>",
        "<p>Methode pour utiliser 2: justifier chaque choix avec une regle.</p>",
        "<p>Methode pour utiliser 3: relire en cherchant fautes et oublis.</p>",
        "<p>Exemple simple 1: phrase courte avec sujet, verbe et complement.</p>",
        "<p>Exemple simple 2: phrase corrigee apres verification de la regle.</p>",
        "<p>Exemple simple 3: transformation d une phrase affirmative en interrogative.</p>",
        "<p>Exemple avance 1: phrase complexe avec connecteurs logiques.</p>",
        "<p>Exemple avance 2: passage du discours direct au discours indirect.</p>",
        "<p>Exemple avance 3: reformulation d un paragraphe en resume.</p>",
        "<p>Astuce memoire 1: apprendre une mini fiche avec mot-cle et exemple.</p>",
        "<p>Astuce memoire 2: dire la regle a voix haute puis l ecrire.</p>",
        "<p>Astuce memoire 3: s entrainer un peu chaque jour.</p>",
        "<p>Erreur frequente 1: confondre nature et fonction d un mot.</p>",
        "<p>Erreur frequente 2: oublier la ponctuation en fin de phrase.</p>",
        "<p>Erreur frequente 3: choisir une reponse sans justifier.</p>",
        "<p>Resume pedagogique 1: je lis, je repere, je choisis, je justifie.</p>",
        "<p>Resume pedagogique 2: je corrige mes erreurs et je recommence.</p>",
        "<p>Resume pedagogique 3: je peux expliquer la regle a un camarade.</p>",
        lesson_svg(title),
    ]
    return "\n".join(lines)


def qcm(question, options, answer, explanation):
    return {
        "type": Exercise.TYPE_QCM,
        "interaction_type": Exercise.TYPE_QCM,
        "question": question,
        "choices_json": options,
        "correct_answer": answer,
        "ai_reason": explanation,
        "media_json": [{"kind": "qcm", "inline_svg": exercise_svg("qcm")}],
    }


def short_ex(kind, question, expected, explanation):
    interaction = {
        "open": Exercise.INTERACTION_OPEN,
        "analyse": Exercise.INTERACTION_COMPREHENSION,
        "application": Exercise.INTERACTION_APPLICATION,
        "drawing": Exercise.INTERACTION_DRAWING,
        "create": Exercise.INTERACTION_APPLICATION,
    }.get(kind, Exercise.INTERACTION_OPEN)
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": interaction,
        "question": question,
        "choices_json": None,
        "correct_answer": expected,
        "ai_reason": explanation,
        "media_json": [{"kind": kind, "inline_svg": exercise_svg(kind)}],
    }


def build_exercises(title):
    return [
        qcm(
            f"QCM: Quelle affirmation correspond le mieux a la lecon '{title}' ?",
            [
                "Je lis la consigne puis je justifie ma reponse.",
                "Je reponds vite sans verifier.",
                "Je copie une phrase sans comprendre.",
            ],
            "Je lis la consigne puis je justifie ma reponse.",
            "Correction detaillee: la bonne demarche est lire, comprendre, puis justifier avec la regle.",
        ),
        short_ex(
            "open",
            f"Question ouverte: explique en 2 phrases ce que tu as compris de '{title}'.",
            "idee principale",
            "Correction detaillee: une bonne reponse reformule la lecon avec des mots simples et une idee claire.",
        ),
        short_ex(
            "analyse",
            "Analyse: releve un indice grammatical important dans la phrase donnee par le professeur.",
            "indice",
            "Correction detaillee: il fallait identifier un indice utile (verbe, accord, ponctuation ou connecteur).",
        ),
        short_ex(
            "application",
            "Transformation: transforme une phrase simple en phrase complexe avec un connecteur.",
            "connecteur",
            "Correction detaillee: on garde le sens de la phrase et on ajoute une liaison logique correcte.",
        ),
        short_ex(
            "application",
            "Vrai/Faux: ecris Vrai ou Faux puis justifie ta reponse en une ligne.",
            "vrai|faux",
            "Correction detaillee: la justification est obligatoire pour montrer la comprehension de la regle.",
        ),
        short_ex(
            "application",
            "Completer: complete la phrase avec le mot qui convient selon la regle.",
            "mot correct",
            "Correction detaillee: on choisit le mot en verifiant sens, accord et contexte.",
        ),
        short_ex(
            "application",
            "Relier: associe chaque element de gauche avec sa definition de droite.",
            "association correcte",
            "Correction detaillee: chaque paire devait respecter la definition exacte vue dans la lecon.",
        ),
        short_ex(
            "analyse",
            "Identifier: identifie la nature ou la fonction des mots soulignes.",
            "identification correcte",
            "Correction detaillee: pour reussir, il fallait observer la place du mot dans la phrase.",
        ),
        short_ex(
            "drawing",
            "Activite dessin: fais un schema de la regle (boites et fleches), puis valide ton dessin.",
            "dessin realise",
            "Correction detaillee: le schema doit montrer la logique de la regle (etapes ou relations).",
        ),
        short_ex(
            "create",
            "Creer: redige 4 lignes en appliquant la lecon sans faute majeure.",
            "production pertinente",
            "Correction detaillee: une bonne production suit la consigne, respecte les accords et reste claire.",
        ),
    ]


class Command(BaseCommand):
    help = "Supprime et remplace completement le module Francais 6eme avec 25 lecons et 10 exercices par lecon."

    def _ensure_assessment_schema_ready(self):
        table_name = Exercise._meta.db_table
        try:
            with connection.cursor() as cursor:
                table_names = connection.introspection.table_names(cursor)
                if table_name not in table_names:
                    raise CommandError(
                        "La table assessment_exercise est absente. Lancez: python manage.py migrate"
                    )

                columns = {
                    col.name
                    for col in connection.introspection.get_table_description(cursor, table_name)
                }
        except (OperationalError, ProgrammingError) as exc:
            raise CommandError(
                f"Impossible de verifier le schema SQL ({exc}). Lancez: python manage.py migrate"
            ) from exc

        if "interaction_type" not in columns:
            raise CommandError(
                "La colonne assessment_exercise.interaction_type est absente. "
                "Lancez: python manage.py migrate assessment"
            )

    @transaction.atomic
    def handle(self, *args, **options):
        self._ensure_assessment_schema_ready()

        level = (
            Level.objects.filter(name__in=["6eme", "6e", "6eme "]).order_by("id").first()
            or Level.objects.filter(name__iexact="6e").order_by("id").first()
            or Level.objects.filter(name__iexact="6eme").order_by("id").first()
        )
        if level is None:
            level = Level.objects.create(name="6eme", order=10, category="MIDDLE")
        else:
            updates = []
            if level.category != "MIDDLE":
                level.category = "MIDDLE"
                updates.append("category")
            if updates:
                level.save(update_fields=updates)

        subjects = Subject.objects.filter(level=level, name__in=["Francais", "Français"])
        subject = subjects.order_by("id").first()
        if subject is None:
            subject = Subject.objects.create(level=level, name="Francais")

        old_lessons = Lesson.objects.filter(subject__level=level, subject__name__in=["Francais", "Français"])
        Exercise.objects.filter(lesson__in=old_lessons).delete()
        old_lessons.delete()

        # Keep one subject label for consistency.
        Subject.objects.filter(level=level, name="Français").exclude(id=subject.id).delete()
        Subject.objects.filter(level=level, name="Francais").exclude(id=subject.id).delete()
        if subject.name != "Francais":
            subject.name = "Francais"
            subject.save(update_fields=["name"])

        lessons_created = 0
        exercises_created = 0

        for index, title in enumerate(LESSON_TITLES, start=1):
            lesson = Lesson.objects.create(
                title=title,
                description=f"Lecon de Francais 6eme: {title}.",
                content=build_content(title),
                visual_assets_json=[
                    {
                        "kind": "illustration",
                        "title": f"Illustration - {title}",
                        "caption": "Observe le visuel puis lis les regles principales.",
                        "inline_svg": lesson_svg(title),
                    }
                ],
                subject=subject,
            )
            lessons_created += 1

            rows = []
            theme = f"L{index:02d}"
            for q_index, ex in enumerate(build_exercises(title), start=1):
                difficulty = 1 if q_index <= 3 else (2 if q_index <= 7 else 3)
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=ex["type"],
                        interaction_type=ex["interaction_type"],
                        question=ex["question"],
                        choices_json=ex["choices_json"],
                        media_json=ex["media_json"],
                        correct_answer=ex["correct_answer"],
                        ai_reason=ex["ai_reason"],
                        difficulty=difficulty,
                        curriculum_tag=f"{CURRICULUM_PREFIX}_{theme}_Q{q_index}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=200)
            exercises_created += len(rows)

        self.stdout.write(self.style.SUCCESS("Francais 6eme remplace avec succes"))
        self.stdout.write(f"Lecons creees: {lessons_created}")
        self.stdout.write(f"Exercices crees: {exercises_created}")
        self.stdout.write(f"level_id={level.id}")
        self.stdout.write(f"subject_id={subject.id}")
