from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_6EME_SVT"

PROGRAM_TITLES = [
    "Définition et description de l'appareil végétatif",
    "Les racines",
    "Les tiges",
    "Les feuilles : description de la feuille",
    "Les feuilles : les différents types de feuilles",
    "Organisation de la fleur : les organes protecteurs",
    "Organisation de la fleur : les organes reproducteurs",
    "Les différents types de fleurs",
    "Le fruit : description du fruit",
    "Les différents types de fruits : les fruits secs",
    "Les différents types de fruits : les fruits charnus",
    "Description et différents types de graines",
]


def lesson_svg(title):
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#ecfdf5'/>"
        "<rect x='18' y='18' width='284' height='144' rx='12' fill='#dcfce7'/>"
        "<rect x='32' y='36' width='256' height='24' rx='8' fill='#86efac'/>"
        "<rect x='32' y='72' width='120' height='14' rx='6' fill='#bfdbfe'/>"
        "<rect x='168' y='72' width='120' height='14' rx='6' fill='#bfdbfe'/>"
        "<rect x='32' y='98' width='256' height='44' rx='8' fill='#fef9c3'/>"
        f"<text x='40' y='52' font-size='11' fill='#14532d'>{title[:34]}</text>"
        "<text x='40' y='116' font-size='10' fill='#1e293b'>Schema svt simplifie</text>"
        "</svg>"
    )


def simple_science_svg(kind):
    if kind == "root":
        return (
            "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
            "<rect width='320' height='180' fill='#f8fafc'/>"
            "<rect x='0' y='90' width='320' height='90' fill='#fef3c7'/>"
            "<line x1='160' y1='20' x2='160' y2='92' stroke='#15803d' stroke-width='6'/>"
            "<line x1='160' y1='92' x2='140' y2='140' stroke='#92400e' stroke-width='4'/>"
            "<line x1='160' y1='92' x2='180' y2='142' stroke='#92400e' stroke-width='4'/>"
            "<text x='174' y='42' font-size='12' fill='#14532d'>Tige</text>"
            "<text x='190' y='130' font-size='12' fill='#92400e'>Racine</text>"
            "</svg>"
        )
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#f8fafc'/>"
        "<ellipse cx='160' cy='100' rx='96' ry='46' fill='#bbf7d0' stroke='#15803d' stroke-width='3'/>"
        "<line x1='160' y1='146' x2='160' y2='170' stroke='#15803d' stroke-width='4'/>"
        "<text x='68' y='98' font-size='12' fill='#14532d'>Limb</text>"
        "<text x='172' y='166' font-size='12' fill='#14532d'>Petiol</text>"
        "</svg>"
    )


def build_lesson_content(title):
    return "\n".join(
        [
            f"<h2 style='color:#166534'>{title}</h2>",
            "<p>1. Introduction: Cette leçon de SVT est faite pour un élève de 6ème débutant.</p>",
            "<p>2. Définition simple: Nous étudions une partie vivante de la plante.</p>",
            "<p>3. Vocabulaire: Un organe est une partie qui a un rôle précis.</p>",
            "<p>4. Vocabulaire: L appareil végétatif aide la plante à vivre et grandir.</p>",
            "<p>5. Explication: Nous observons d abord la forme de l organe.</p>",
            "<p>6. Explication: Ensuite, nous observons sa position sur la plante.</p>",
            "<p>7. Explication: Enfin, nous donnons son rôle avec des mots simples.</p>",
            "<p>8. Règle: Toujours relier structure et fonction en SVT.</p>",
            "<p>9. Règle: Un même organe peut avoir des formes différentes.</p>",
            "<p>10. Règle: Le milieu influence l aspect de la plante.</p>",
            "<p>11. Exemple concret 1: Le haricot a une racine visible et une tige fine.</p>",
            "<p>12. Exemple concret 2: Le manguier a une tige dure appelée tronc.</p>",
            "<p>13. Exemple concret 3: La feuille de papayer est grande et découpée.</p>",
            "<p>14. Exemple concret 4: Une fleur attire les insectes par sa couleur.</p>",
            "<p>15. Exemple concret 5: Le fruit protège la graine.</p>",
            "<p>16. Observation guidée: Regarde couleur, forme, taille et texture.</p>",
            "<p>17. Observation guidée: Compare deux plantes du quartier ou du jardin.</p>",
            "<p>18. Observation guidée: Note les différences dans un petit tableau.</p>",
            "<p>19. Mini dialogue:</p>",
            "<p>20. A: Qu est-ce que tu observes sur cette plante ?</p>",
            "<p>21. B: Je vois une tige, des feuilles et une racine.</p>",
            "<p>22. A: Quel est le rôle de la racine ?</p>",
            "<p>23. B: Elle fixe la plante et absorbe l eau.</p>",
            "<p>24. Erreur fréquente: Confondre organe protecteur et organe reproducteur.</p>",
            "<p>25. Erreur fréquente: Donner une définition sans exemple.</p>",
            "<p>26. Erreur fréquente: Oublier le rôle de l organe observé.</p>",
            "<p>27. Astuce: Fais un petit schéma et ajoute des flèches.</p>",
            "<p>28. Astuce: Relis les mots scientifiques puis reformule avec tes mots.</p>",
            "<p>29. Résumé: Une plante a des organes avec des rôles complémentaires.</p>",
            "<p>30. Résumé: Observer + nommer + expliquer = bonne méthode en SVT.</p>",
            "<p>31. Mot-clé à retenir: ORGANE.</p>",
            lesson_svg(title),
        ]
    )


def qcm_ex(title):
    return {
        "type": Exercise.TYPE_QCM,
        "interaction_type": Exercise.TYPE_QCM,
        "question": f"QCM: Quel énoncé est correct pour la leçon '{title}' ?",
        "choices_json": [
            "Un organe a une structure et une fonction.",
            "Une plante n a pas de parties différentes.",
            "Le fruit n a aucun rôle.",
        ],
        "correct_answer": "Un organe a une structure et une fonction.",
        "ai_reason": "Correction: en SVT, chaque organe de la plante a une forme et un rôle.",
    }


def short_ex(question, answer, explanation, interaction):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": interaction,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
        "ai_reason": explanation,
    }


def build_exercises(title):
    return [
        qcm_ex(title),
        short_ex(
            "Vrai/Faux: La racine absorbe l eau du sol.",
            "vrai",
            "Correction: vrai, la racine absorbe l eau et des sels minéraux.",
            Exercise.INTERACTION_COMPREHENSION,
        ),
        short_ex(
            "Compléter: La ______ protège souvent la graine.",
            "fruit",
            "Correction: le fruit protège la graine chez les plantes à fleurs.",
            Exercise.INTERACTION_APPLICATION,
        ),
        short_ex(
            "Associer: Associe organe et rôle (racine/fixation, feuille/photosynthèse, fleur/reproduction).",
            "association correcte",
            "Correction: chaque organe possède un rôle précis dans la vie de la plante.",
            Exercise.INTERACTION_APPLICATION,
        ),
        short_ex(
            "Définition: Donne une définition simple du mot 'organe'.",
            "partie de la plante avec un role",
            "Correction: un organe est une partie d un être vivant qui a une fonction.",
            Exercise.INTERACTION_OPEN,
        ),
        short_ex(
            "Observation image: Observe l illustration et cite 2 éléments visibles.",
            "deux elements visibles",
            "Correction: il fallait nommer deux organes visibles sur l image.",
            Exercise.INTERACTION_COMPREHENSION,
        ),
        short_ex(
            "Question courte: Pourquoi la feuille est importante pour la plante ?",
            "fabrique la nourriture",
            "Correction: la feuille participe à la fabrication de nourriture (photosynthèse).",
            Exercise.INTERACTION_OPEN,
        ),
        short_ex(
            "Schéma à légender: Légende le schéma avec 3 mots scientifiques.",
            "legendes correctes",
            "Correction: on attend trois légendes exactes placées au bon endroit.",
            Exercise.INTERACTION_DRAWING,
        ),
        short_ex(
            "Application pratique: Observe une plante près de toi et décris un organe.",
            "description pertinente",
            "Correction: bonne réponse si organe nommé + description + rôle simple.",
            Exercise.INTERACTION_APPLICATION,
        ),
        short_ex(
            "Réflexion scientifique: Explique en 2 lignes pourquoi les organes travaillent ensemble.",
            "cooperation des organes",
            "Correction: les organes se complètent pour assurer vie, croissance et reproduction.",
            Exercise.INTERACTION_APPLICATION,
        ),
    ]


class Command(BaseCommand):
    help = "Remplace completement SVT 6eme selon le programme officiel fourni."

    @transaction.atomic
    def handle(self, *args, **options):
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

        subject = Subject.objects.filter(level=level, name__iexact="SVT").order_by("id").first()
        if subject is None:
            subject = Subject.objects.create(level=level, name="SVT")

        old_lessons = Lesson.objects.filter(subject__level=level, subject__name__iexact="SVT")
        Exercise.objects.filter(lesson__in=old_lessons).delete()
        old_lessons.delete()

        lessons_created = 0
        exercises_created = 0

        for idx, title in enumerate(PROGRAM_TITLES, start=1):
            lesson = Lesson.objects.create(
                title=title,
                description=f"Lecon SVT 6eme: {title}.",
                content=build_lesson_content(title),
                visual_assets_json=[
                    {
                        "kind": "schema_annote",
                        "image_url": "",
                        "image_caption": "Schema annote de la lecon.",
                        "inline_svg": lesson_svg(title),
                    },
                    {
                        "kind": "dessin_scientifique",
                        "image_url": "",
                        "image_caption": "Dessin scientifique simple.",
                        "inline_svg": simple_science_svg("root" if "racines" in title.lower() else "leaf"),
                    },
                    {
                        "kind": "illustration_reelle",
                        "image_url": "",
                        "image_caption": "Illustration reelle non disponible: schema SVG pedagogique utilise.",
                        "inline_svg": lesson_svg(title),
                    },
                ],
                subject=subject,
            )
            lessons_created += 1

            exercises = []
            for q_idx, ex in enumerate(build_exercises(title), start=1):
                exercises.append(
                    Exercise(
                        lesson=lesson,
                        type=ex["type"],
                        interaction_type=ex["interaction_type"],
                        question=ex["question"],
                        choices_json=ex["choices_json"],
                        media_json=[
                            {
                                "kind": "exercise_visual",
                                "image_url": "",
                                "image_caption": "Support visuel de l exercice.",
                                "inline_svg": lesson_svg(title),
                            }
                        ],
                        correct_answer=ex["correct_answer"],
                        ai_reason=ex["ai_reason"],
                        difficulty=1 if q_idx <= 3 else (2 if q_idx <= 7 else 3),
                        curriculum_tag=f"{CURRICULUM_PREFIX}_L{idx:02d}_Q{q_idx}",
                    )
                )
            Exercise.objects.bulk_create(exercises, batch_size=200)
            exercises_created += len(exercises)

        self.stdout.write(self.style.SUCCESS("SVT 6eme remplace avec succes"))
        self.stdout.write(f"Lecons creees: {lessons_created}")
        self.stdout.write(f"Exercices crees: {exercises_created}")
        self.stdout.write(f"level_id={level.id}")
        self.stdout.write(f"subject_id={subject.id}")
