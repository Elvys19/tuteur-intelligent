from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CE1_GEOMETRIE"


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
        "theme": "CARRE_GENERALITES",
        "title": "Le carré (généralités)",
        "content": """
<h2 style="color:#0f766e">Le carré (généralités)</h2>
<p>Un carré est une figure qui a <strong>4 côtés égaux</strong>.</p>
<p>Il a aussi <strong>4 angles droits</strong>.</p>
<p>Ses côtés opposés sont parallèles.</p>
<p>Le carré est un cas particulier du rectangle.</p>
<p>On le reconnaît facilement grâce à ses côtés de même longueur.</p>
""".strip(),
        "exercises": [
            qcm("Un carré a combien de côtés ?", ["3", "4", "5"], "4"),
            short("Les côtés d’un carré sont-ils égaux ?", "oui"),
            qcm("Un carré a des angles...", ["droits", "aigus", "obtus"], "droits"),
            short("Combien d’angles droits a un carré ?", "4"),
            qcm("Le carré est proche du...", ["rectangle", "cercle", "triangle"], "rectangle"),
            short("Nomme une propriété du carré.", "4 côtés égaux"),
            short("Un carré a-t-il des côtés parallèles ?", "oui"),
            qcm("Le carré est une figure...", ["ronde", "plane", "ouverte"], "plane"),
            short("Donne un objet de forme carrée.", "carreau"),
            qcm("Un carré a-t-il 4 sommets ?", ["oui", "non", "parfois"], "oui"),
        ],
    },
    {
        "theme": "PERIMETRE_CARRE",
        "title": "Le calcul du périmètre du carré",
        "content": """
<h2 style="color:#0f766e">Le calcul du périmètre du carré</h2>
<p>Le périmètre est la longueur du tour de la figure.</p>
<p>Pour un carré, on utilise la formule <strong>P = 4 × côté</strong>.</p>
<p>Si le côté vaut 5 cm, alors le périmètre vaut 20 cm.</p>
<p>On peut aussi additionner les 4 côtés.</p>
<p>Le résultat s’écrit en unité de longueur (cm, m...).</p>
""".strip(),
        "exercises": [
            short("Formule du périmètre du carré ?", "P = 4 × côté"),
            short("Côté = 3 cm, périmètre = ?", "12"),
            short("Côté = 6 cm, périmètre = ?", "24"),
            qcm("Si côté = 10, P =", ["20", "30", "40"], "40"),
            short("Côté = 8 cm, périmètre = ?", "32"),
            qcm("Le périmètre mesure...", ["surface", "tour", "volume"], "tour"),
            short("Côté = 9 m, périmètre = ?", "36"),
            short("Côté = 12 cm, périmètre = ?", "48"),
            qcm("Multiplier le côté par...", ["2", "3", "4"], "4"),
            short("Périmètre si côté = 1 cm ?", "4"),
        ],
    },
    {
        "theme": "COTE_CARRE",
        "title": "Le calcul du côté du carré",
        "content": """
<h2 style="color:#0f766e">Le calcul du côté du carré</h2>
<p>Si on connaît le périmètre d’un carré, on peut trouver son côté.</p>
<p>La formule est <strong>côté = P ÷ 4</strong>.</p>
<p>Exemple: si P = 20 cm, alors côté = 5 cm.</p>
<p>Il faut bien diviser par 4 car un carré a 4 côtés égaux.</p>
<p>Cette méthode permet de vérifier rapidement un exercice.</p>
""".strip(),
        "exercises": [
            short("Formule du côté d’un carré ?", "côté = P ÷ 4"),
            short("P = 16 cm, côté = ?", "4"),
            short("P = 40 cm, côté = ?", "10"),
            qcm("P = 28 cm, côté =", ["6", "7", "8"], "7"),
            short("P = 36 m, côté = ?", "9"),
            qcm("On divise le périmètre par...", ["2", "3", "4"], "4"),
            short("P = 12 cm, côté = ?", "3"),
            short("P = 100 cm, côté = ?", "25"),
            qcm("Un carré de côté 5 a P=", ["10", "15", "20"], "20"),
            short("P = 8 cm, côté = ?", "2"),
        ],
    },
    {
        "theme": "RECTANGLE_GENERALITES",
        "title": "Le rectangle (généralités)",
        "content": """
<h2 style="color:#0f766e">Le rectangle (généralités)</h2>
<p>Un rectangle est une figure à <strong>4 côtés</strong> et <strong>4 angles droits</strong>.</p>
<p>Ses côtés opposés sont égaux et parallèles.</p>
<p>Il a une longueur (L) et une largeur (l).</p>
<p>Si L = l, le rectangle devient un carré.</p>
<p>Le rectangle est très utilisé dans la vie courante (tableau, porte, écran).</p>
""".strip(),
        "exercises": [
            qcm("Le rectangle a combien de côtés ?", ["3", "4", "5"], "4"),
            short("Le rectangle a-t-il 4 angles droits ?", "oui"),
            qcm("Les côtés opposés sont...", ["égaux", "courbes", "ouverts"], "égaux"),
            short("Un rectangle a une longueur et une...", "largeur"),
            qcm("Si L = l, on obtient un...", ["triangle", "carré", "cercle"], "carré"),
            short("Donne un objet en forme de rectangle.", "porte"),
            short("Les côtés opposés sont-ils parallèles ?", "oui"),
            qcm("Le rectangle est une figure...", ["plane", "solide", "ronde"], "plane"),
            short("Combien de sommets a un rectangle ?", "4"),
            qcm("Le rectangle est utile pour...", ["géométrie", "musique", "danse"], "géométrie"),
        ],
    },
    {
        "theme": "DEMI_PERIMETRE_RECTANGLE",
        "title": "Le calcul du ½ périmètre du rectangle",
        "content": """
<h2 style="color:#0f766e">Le calcul du ½ périmètre du rectangle</h2>
<p>Le demi-périmètre d’un rectangle est la somme de la longueur et de la largeur.</p>
<p>On écrit <strong>P/2 = L + l</strong>.</p>
<p>Exemple: L = 8 cm et l = 3 cm, alors P/2 = 11 cm.</p>
<p>Le demi-périmètre aide à trouver rapidement le périmètre total.</p>
<p>Il est utile aussi pour calculer une dimension manquante.</p>
""".strip(),
        "exercises": [
            short("Formule du demi-périmètre ?", "P/2 = L + l"),
            short("L=7, l=2, P/2=?", "9"),
            short("L=10, l=4, P/2=?", "14"),
            qcm("Si L=6 et l=6, P/2=", ["6", "10", "12"], "12"),
            short("L=9, l=1, P/2=?", "10"),
            qcm("Le demi-périmètre est...", ["L+l", "L-l", "Lxl"], "L+l"),
            short("L=12, l=5, P/2=?", "17"),
            short("L=4, l=3, P/2=?", "7"),
            qcm("Si L=15 et l=5, P/2=", ["10", "20", "30"], "20"),
            short("L=20, l=2, P/2=?", "22"),
        ],
    },
    {
        "theme": "PERIMETRE_RECTANGLE",
        "title": "Le calcul du périmètre du rectangle",
        "content": """
<h2 style="color:#0f766e">Le calcul du périmètre du rectangle</h2>
<p>Le périmètre du rectangle correspond au tour de la figure.</p>
<p>On utilise la formule <strong>P = 2 × (L + l)</strong>.</p>
<p>Exemple: L = 6 cm et l = 4 cm, alors P = 2 × 10 = 20 cm.</p>
<p>On peut aussi faire L + l + L + l.</p>
<p>Toujours garder la même unité dans le calcul.</p>
""".strip(),
        "exercises": [
            short("Formule du périmètre du rectangle ?", "P = 2 × (L + l)"),
            short("L=5, l=3, P=?", "16"),
            short("L=9, l=2, P=?", "22"),
            qcm("L=10, l=4, P=", ["14", "24", "28"], "28"),
            short("L=7, l=7, P=?", "28"),
            qcm("On multiplie (L+l) par...", ["2", "3", "4"], "2"),
            short("L=12, l=1, P=?", "26"),
            short("L=8, l=6, P=?", "28"),
            qcm("L=3, l=2, P=", ["5", "10", "12"], "10"),
            short("L=15, l=5, P=?", "40"),
        ],
    },
    {
        "theme": "DIMENSION_RECTANGLE",
        "title": "Le calcul d’une dimension du rectangle",
        "content": """
<h2 style="color:#0f766e">Le calcul d’une dimension du rectangle</h2>
<p>Si on connaît le périmètre et une dimension, on peut trouver l’autre.</p>
<p>On commence par calculer <strong>L + l = P ÷ 2</strong>.</p>
<p>Puis on fait la soustraction pour trouver la dimension manquante.</p>
<p>Exemple: P=30 et L=10, alors l=5.</p>
<p>Cette méthode marche dans les deux sens (trouver L ou l).</p>
""".strip(),
        "exercises": [
            short("Si P=20 et L=6, l=?", "4"),
            short("Si P=30 et l=5, L=?", "10"),
            short("Si P=24 et L=8, l=?", "4"),
            qcm("Si P=18 et l=4, L=", ["4", "5", "6"], "5"),
            short("Si P=40 et L=12, l=?", "8"),
            qcm("Première étape :", ["P÷2", "P×2", "P-L"], "P÷2"),
            short("Si P=50 et l=15, L=?", "10"),
            short("Si P=14 et L=3, l=?", "4"),
            qcm("Si P=26 et L=9, l=", ["3", "4", "5"], "4"),
            short("Si P=60 et L=20, l=?", "10"),
        ],
    },
    {
        "theme": "TRIANGLE_GENERALITES",
        "title": "Le triangle (généralités)",
        "content": """
<h2 style="color:#0f766e">Le triangle (généralités)</h2>
<p>Un triangle est une figure plane qui a <strong>3 côtés</strong>.</p>
<p>Il possède aussi <strong>3 sommets</strong> et <strong>3 angles</strong>.</p>
<p>Il existe plusieurs triangles: équilatéral, isocèle, rectangle...</p>
<p>Le triangle est une figure de base en géométrie.</p>
<p>On peut le tracer avec une règle en reliant trois points.</p>
""".strip(),
        "exercises": [
            qcm("Un triangle a combien de côtés ?", ["2", "3", "4"], "3"),
            short("Un triangle a combien de sommets ?", "3"),
            qcm("Un triangle a combien d’angles ?", ["2", "3", "4"], "3"),
            short("Cite un type de triangle.", "équilatéral"),
            qcm("Le triangle est une figure...", ["plane", "ronde", "courbe"], "plane"),
            short("Peut-on tracer un triangle avec une règle ?", "oui"),
            short("Combien de points faut-il relier pour un triangle ?", "3"),
            qcm("Un triangle rectangle contient...", ["un angle droit", "deux angles droits", "aucun angle"], "un angle droit"),
            short("Donne un exemple d’objet triangulaire.", "panneau"),
            qcm("Le triangle est étudié en...", ["géométrie", "histoire", "musique"], "géométrie"),
        ],
    },
]


class Command(BaseCommand):
    help = "Remplace CE1 > Géométrie par 8 leçons et 10 exercices par leçon."

    @transaction.atomic
    def handle(self, *args, **options):
        ce1_levels = list(Level.objects.filter(name__iexact="CE1").order_by("id"))
        if not ce1_levels:
            level = Level.objects.create(name="CE1", order=3, category="PRIMARY")
            ce1_levels = [level]
        else:
            level = ce1_levels[0]
            updates = []
            if level.name != "CE1":
                level.name = "CE1"
                updates.append("name")
            if level.category != "PRIMARY":
                level.category = "PRIMARY"
                updates.append("category")
            if updates:
                level.save(update_fields=updates)

        subjects_qs = Subject.objects.filter(level__in=ce1_levels).filter(
            Q(name__iexact="Géométrie") | Q(name__iexact="Geometrie")
        )
        lessons_qs = Lesson.objects.filter(subject__in=subjects_qs)
        Exercise.objects.filter(lesson__in=lessons_qs).delete()
        lessons_qs.delete()
        subjects_qs.delete()

        subject = Subject.objects.create(level=level, name="Géométrie")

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
            for idx, item in enumerate(lesson_data["exercises"], start=1):
                difficulty = 1 if idx <= 3 else (2 if idx <= 7 else 3)
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=item["type"],
                        question=item["question"],
                        choices_json=item["choices_json"],
                        correct_answer=item["correct_answer"],
                        difficulty=difficulty,
                        curriculum_tag=f"{CURRICULUM_PREFIX}_{lesson_data['theme']}_Q{idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        self.stdout.write(self.style.SUCCESS("CE1 > Géométrie mis à jour"))
        self.stdout.write(f"Leçons créées: {lessons_created}")
        self.stdout.write(f"Exercices créés: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
