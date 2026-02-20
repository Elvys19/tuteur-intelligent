from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.utils import OperationalError, ProgrammingError

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_6EME_MATHEMATIQUES"

PROGRAM = [
    "Propriétés de l'addition",
    "Comparaison de nombres",
    "Addition d'un entier et d'une fraction",
    "Ecriture décimale d'une fraction décimale",
    "Multiplication d'un décimal par une fraction",
    "Règles de priorité des opérations",
    "Distributivité de la multiplication par rapport à l'addition",
    "Addition de nombres relatifs",
    "Valeur absolue d'un entier relatif",
    "Comparaison, rangement de nombres relatifs",
    "Droites du plan",
    "Médiatrice d'un segment",
    "Le triangle - vocabulaire",
    "Triangles particuliers",
    "Droites particulières dans un triangle",
    "Points particuliers dans un triangle",
    "Le parallélogramme - définition",
    "Périmètre et aire du parallélogramme",
    "Parallélogrammes particuliers",
    "Le parallélépipède rectangle - observation et description",
    "Le parallélépipède rectangle - réalisation d'un patron",
    "Le parallélépipède rectangle - volume",
    "Le cube - observation et description",
    "Le cube - représentation en perspective cavalière",
]


def svg_lines():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<line x1='30' y1='40' x2='290' y2='120' stroke='#1d4ed8' stroke-width='3'/>"
        "<line x1='30' y1='120' x2='290' y2='40' stroke='#059669' stroke-width='3'/>"
        "<text x='34' y='32' font-size='11'>d1</text><text x='286' y='34' font-size='11'>d2</text>"
        "</svg>"
    )


def svg_mediatrice():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<line x1='60' y1='100' x2='260' y2='100' stroke='#1e293b' stroke-width='3'/>"
        "<line x1='160' y1='30' x2='160' y2='160' stroke='#dc2626' stroke-width='3'/>"
        "<circle cx='160' cy='100' r='4' fill='#dc2626'/>"
        "<text x='116' y='92' font-size='11'>milieu M</text>"
        "</svg>"
    )


def svg_triangle():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<polygon points='70,140 250,140 160,40' fill='#dbeafe' stroke='#1d4ed8' stroke-width='3'/>"
        "<text x='62' y='154' font-size='11'>A</text><text x='252' y='154' font-size='11'>B</text>"
        "<text x='158' y='34' font-size='11'>C</text>"
        "</svg>"
    )


def svg_triangle_special():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<polygon points='60,140 160,40 260,140' fill='#dcfce7' stroke='#15803d' stroke-width='3'/>"
        "<line x1='160' y1='40' x2='160' y2='140' stroke='#dc2626' stroke-width='2'/>"
        "<text x='132' y='160' font-size='11'>isoscele</text>"
        "</svg>"
    )


def svg_triangle_lines():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<polygon points='70,140 250,140 160,40' fill='none' stroke='#1d4ed8' stroke-width='3'/>"
        "<line x1='160' y1='40' x2='160' y2='140' stroke='#dc2626' stroke-width='2'/>"
        "<line x1='70' y1='140' x2='205' y2='90' stroke='#059669' stroke-width='2'/>"
        "<line x1='250' y1='140' x2='118' y2='92' stroke='#f59e0b' stroke-width='2'/>"
        "</svg>"
    )


def svg_triangle_points():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<polygon points='70,140 250,140 160,40' fill='none' stroke='#1d4ed8' stroke-width='3'/>"
        "<circle cx='160' cy='102' r='4' fill='#dc2626'/><text x='168' y='106' font-size='11'>G</text>"
        "<circle cx='160' cy='95' r='4' fill='#059669'/><text x='144' y='90' font-size='11'>O</text>"
        "</svg>"
    )


def svg_parallelogram():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<polygon points='80,130 230,130 270,70 120,70' fill='#fde68a' stroke='#92400e' stroke-width='3'/>"
        "<line x1='80' y1='130' x2='120' y2='70' stroke='#dc2626' stroke-dasharray='5 4'/>"
        "<line x1='230' y1='130' x2='270' y2='70' stroke='#dc2626' stroke-dasharray='5 4'/>"
        "</svg>"
    )


def svg_parallelepipede():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<polygon points='70,120 180,120 180,60 70,60' fill='none' stroke='#1d4ed8' stroke-width='3'/>"
        "<polygon points='110,95 220,95 220,35 110,35' fill='none' stroke='#1d4ed8' stroke-width='3'/>"
        "<line x1='70' y1='60' x2='110' y2='35' stroke='#1d4ed8' stroke-width='3'/>"
        "<line x1='180' y1='60' x2='220' y2='35' stroke='#1d4ed8' stroke-width='3'/>"
        "<line x1='180' y1='120' x2='220' y2='95' stroke='#1d4ed8' stroke-width='3'/>"
        "</svg>"
    )


def svg_patron():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<rect x='90' y='70' width='50' height='40' fill='#bfdbfe' stroke='#1d4ed8'/>"
        "<rect x='140' y='70' width='50' height='40' fill='#bfdbfe' stroke='#1d4ed8'/>"
        "<rect x='190' y='70' width='50' height='40' fill='#bfdbfe' stroke='#1d4ed8'/>"
        "<rect x='140' y='30' width='50' height='40' fill='#bbf7d0' stroke='#15803d'/>"
        "<rect x='140' y='110' width='50' height='40' fill='#fde68a' stroke='#92400e'/>"
        "</svg>"
    )


def svg_cube_perspective():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<rect x='90' y='60' width='90' height='90' fill='none' stroke='#1d4ed8' stroke-width='3'/>"
        "<rect x='130' y='30' width='90' height='90' fill='none' stroke='#1d4ed8' stroke-width='3'/>"
        "<line x1='90' y1='60' x2='130' y2='30' stroke='#1d4ed8' stroke-width='3'/>"
        "<line x1='180' y1='60' x2='220' y2='30' stroke='#1d4ed8' stroke-width='3'/>"
        "<line x1='180' y1='150' x2='220' y2='120' stroke='#1d4ed8' stroke-width='3'/>"
        "</svg>"
    )


def default_svg():
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#ecfeff'/>"
        "<rect x='20' y='20' width='280' height='140' rx='12' fill='#bfdbfe'/>"
        "<text x='38' y='92' font-size='14' fill='#0f172a'>Math 6eme - Schema simple</text>"
        "</svg>"
    )


def figure_for_title(title):
    t = title.lower()
    if "droites du plan" in t:
        return svg_lines()
    if "médiatrice" in t or "mediatrice" in t:
        return svg_mediatrice()
    if "triangle - vocabulaire" in t:
        return svg_triangle()
    if "triangles particuliers" in t:
        return svg_triangle_special()
    if "droites particulières" in t or "droites particulieres" in t:
        return svg_triangle_lines()
    if "points particuliers" in t:
        return svg_triangle_points()
    if "parallélogramme" in t or "parallelogramme" in t:
        return svg_parallelogram()
    if "parallélépipède" in t or "parallelepipede" in t:
        if "patron" in t:
            return svg_patron()
        return svg_parallelepipede()
    if "cube - représentation" in t or "cube - representation" in t:
        return svg_cube_perspective()
    if "cube - observation" in t:
        return svg_cube_perspective()
    return default_svg()


def build_lesson_content(title):
    lines = [
        f"<h2 style='color:#0f766e'>{title}</h2>",
        "<p>1. Introduction: Cette lecon suit le programme de mathematiques de 6eme.</p>",
        "<p>2. Definition simple: on apprend la notion avec des mots clairs et des etapes.</p>",
        "<p>3. Objectif: savoir reconnaitre la regle puis l appliquer correctement.</p>",
        "<p>4. Etape 1: lire la consigne lentement.</p>",
        "<p>5. Etape 2: identifier les nombres ou les elements geometriques.</p>",
        "<p>6. Etape 3: choisir la bonne regle.</p>",
        "<p>7. Etape 4: faire le calcul ou la construction.</p>",
        "<p>8. Etape 5: verifier le resultat final.</p>",
        "<p>9. Vocabulaire: somme, difference, produit, quotient, segment, droite, angle.</p>",
        "<p>10. Regle importante: bien respecter l ordre des operations en calcul.</p>",
        "<p>11. Regle importante: en geometrie, tracer avec precision (regle, equerre, compas).</p>",
        "<p>12. Exemple simple 1: 8 + 5 = 13.</p>",
        "<p>13. Exemple simple 2: 12 - 7 = 5.</p>",
        "<p>14. Exemple simple 3: 3 x 4 = 12.</p>",
        "<p>15. Exemple simple 4: 20 / 5 = 4.</p>",
        "<p>16. Exemple simple 5: une mediatrice coupe un segment en deux parties egales.</p>",
        "<p>17. Exemple applique 1: comparer deux nombres avec les symboles >, <, =.</p>",
        "<p>18. Exemple applique 2: ranger des nombres du plus petit au plus grand.</p>",
        "<p>19. Exemple applique 3: calculer un perimetre en additionnant les cotes.</p>",
        "<p>20. Exemple applique 4: calculer une aire avec la formule adaptee.</p>",
        "<p>21. Exemple applique 5: decrire un solide (faces, aretes, sommets).</p>",
        "<p>22. Erreur frequente: oublier les parenthèses dans un calcul.</p>",
        "<p>23. Erreur frequente: confondre aire et perimetre.</p>",
        "<p>24. Erreur frequente: tracer une figure sans respecter les mesures.</p>",
        "<p>25. Astuce: souligner les donnees utiles avant de commencer.</p>",
        "<p>26. Astuce: ecrire chaque etape du calcul.</p>",
        "<p>27. Astuce: faire un schema rapide pour les problemes.</p>",
        "<p>28. Resume: je lis, je choisis la regle, je calcule, je controle.</p>",
        "<p>29. Resume: en geometrie, je trace proprement puis je justifie.</p>",
        "<p>30. Mot-cle a retenir: METHODE.</p>",
        "<p>31. Objectif final: devenir autonome sur des exercices de 6eme.</p>",
    ]
    return "\n".join(lines)


def build_objectives(title):
    return [
        f"Comprendre la notion: {title}.",
        "Savoir appliquer la regle dans un exercice standard.",
        "Savoir expliquer sa demarche avec un vocabulaire simple.",
    ]


def ex_qcm(title):
    return {
        "type": Exercise.TYPE_QCM,
        "interaction_type": Exercise.TYPE_QCM,
        "question": f"QCM: Quelle affirmation est correcte pour la lecon '{title}' ?",
        "choices_json": [
            "Je lis la consigne et j applique la regle adaptee.",
            "Je fais le calcul au hasard.",
            "Je donne la reponse sans etapes.",
        ],
        "correct_answer": "Je lis la consigne et j applique la regle adaptee.",
        "ai_reason": "Correction: la bonne methode est lire, choisir la regle, puis verifier.",
    }


def ex_short(label, question, answer, explanation, interaction=Exercise.INTERACTION_APPLICATION):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": interaction,
        "question": f"{label}: {question}",
        "choices_json": None,
        "correct_answer": answer,
        "ai_reason": explanation,
    }


def build_exercises(title):
    return [
        ex_qcm(title),
        ex_short(
            "Vrai/Faux",
            "Une bonne reponse en mathematiques doit etre justifiee.",
            "vrai",
            "C est vrai: une bonne demarche montre les etapes du raisonnement.",
            Exercise.INTERACTION_COMPREHENSION,
        ),
        ex_short(
            "Calcul",
            "Calcule: 15 + 9 - 4",
            "20",
            "On fait 15 + 9 = 24 puis 24 - 4 = 20.",
        ),
        ex_short(
            "Probleme",
            "Un cahier coute 250 F. Tu en achetes 3. Combien paies-tu ?",
            "750",
            "On multiplie 250 par 3, donc 750 F.",
            Exercise.INTERACTION_APPLICATION,
        ),
        ex_short(
            "Question courte",
            "Donne la regle a appliquer en une phrase.",
            "regle correcte",
            "La reponse doit citer la regle de la lecon avec des mots simples.",
            Exercise.INTERACTION_OPEN,
        ),
        ex_short(
            "Application",
            "Applique la regle sur un exemple de ton choix.",
            "application correcte",
            "Une bonne reponse contient une etape claire et un resultat justifie.",
            Exercise.INTERACTION_APPLICATION,
        ),
        ex_short(
            "Calcul",
            "Calcule: (18 - 6) x 2",
            "24",
            "On commence par la parenthese: 18 - 6 = 12 puis 12 x 2 = 24.",
        ),
        ex_short(
            "Probleme",
            "Un rectangle a longueur 8 cm et largeur 3 cm. Donne son perimetre.",
            "22",
            "Perimetre = 2 x (8 + 3) = 22 cm.",
            Exercise.INTERACTION_APPLICATION,
        ),
        ex_short(
            "Question courte",
            "Quelle erreur faut-il eviter dans cette lecon ?",
            "erreur pertinente",
            "Une reponse correcte cite une erreur frequente vue dans le cours.",
            Exercise.INTERACTION_COMPREHENSION,
        ),
        ex_short(
            "Application",
            "Cree un mini-exercice et donne sa solution.",
            "creation correcte",
            "La solution doit etre cohérente avec l exercice propose.",
            Exercise.INTERACTION_APPLICATION,
        ),
    ]


class Command(BaseCommand):
    help = "Remplace le contenu Mathematiques 6eme avec le programme Burkina Faso (24 lecons)."

    def _ensure_schema_ready(self):
        table_name = Exercise._meta.db_table
        try:
            with connection.cursor() as cursor:
                table_names = connection.introspection.table_names(cursor)
                if table_name not in table_names:
                    raise CommandError("Table assessment_exercise absente. Lancez: python manage.py migrate")
                columns = {col.name for col in connection.introspection.get_table_description(cursor, table_name)}
        except (OperationalError, ProgrammingError) as exc:
            raise CommandError(f"Verification schema impossible ({exc}). Lancez: python manage.py migrate") from exc
        if "interaction_type" not in columns:
            raise CommandError(
                "La colonne assessment_exercise.interaction_type est absente. Lancez: python manage.py migrate assessment"
            )

    @transaction.atomic
    def handle(self, *args, **options):
        self._ensure_schema_ready()

        level = (
            Level.objects.filter(name__iexact="6eme").order_by("id").first()
            or Level.objects.filter(name__iexact="6e").order_by("id").first()
            or Level.objects.filter(name__iexact="6ème").order_by("id").first()
        )
        if level is None:
            level = Level.objects.create(name="6eme", order=10, category="MIDDLE")
        elif level.category != "MIDDLE":
            level.category = "MIDDLE"
            level.save(update_fields=["category"])

        subject = (
            Subject.objects.filter(level=level, name__in=["Mathématiques", "Mathematiques", "Maths"]).order_by("id").first()
        )
        if subject is None:
            subject = Subject.objects.create(level=level, name="Mathematiques")

        old_lessons = Lesson.objects.filter(subject__level=level, subject__name__in=["Mathématiques", "Mathematiques", "Maths"])
        Exercise.objects.filter(lesson__in=old_lessons).delete()
        old_lessons.delete()
        Subject.objects.filter(level=level, name__in=["Mathématiques", "Maths"]).exclude(id=subject.id).delete()
        if subject.name != "Mathematiques":
            subject.name = "Mathematiques"
            subject.save(update_fields=["name"])

        lesson_count = 0
        exercise_count = 0

        for idx, title in enumerate(PROGRAM, start=1):
            figure_svg = figure_for_title(title)
            lesson = Lesson.objects.create(
                title=title,
                description=f"Lecon de mathematiques 6eme: {title}.",
                summary=f"Resume: {title} en 6eme, methode pas a pas et exercices d application.",
                order_index=idx,
                estimated_duration_minutes=45,
                objectives_json=build_objectives(title),
                content=build_lesson_content(title),
                visual_assets_json=[
                    {
                        "kind": "schema",
                        "title": f"Schema - {title}",
                        "caption": "Observe la figure avant de commencer les exercices.",
                        "inline_svg": figure_svg,
                    }
                ],
                subject=subject,
            )
            lesson_count += 1

            rows = []
            for q_idx, ex in enumerate(build_exercises(title), start=1):
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=ex["type"],
                        interaction_type=ex["interaction_type"],
                        question=ex["question"],
                        choices_json=ex["choices_json"],
                        media_json=[{"kind": "figure", "inline_svg": figure_svg}],
                        correct_answer=ex["correct_answer"],
                        ai_reason=ex["ai_reason"],
                        difficulty=1 if q_idx <= 3 else (2 if q_idx <= 7 else 3),
                        curriculum_tag=f"{CURRICULUM_PREFIX}_L{idx:02d}_Q{q_idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=200)
            exercise_count += len(rows)

        self.stdout.write(self.style.SUCCESS("Mathematiques 6eme remplace avec succes"))
        self.stdout.write(f"Lecons creees: {lesson_count}")
        self.stdout.write(f"Exercices crees: {exercise_count}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
