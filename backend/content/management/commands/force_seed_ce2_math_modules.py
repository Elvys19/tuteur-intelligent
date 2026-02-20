from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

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


GEOMETRIE_LESSONS = [
    {
        "code": "G1",
        "title": "Les lignes : règle, ficelle, compas",
        "content": """
<h2 style="color:#0f766e">Les lignes : règle, ficelle, compas</h2>
<p>Une ligne est une trace droite ou courbe. Pour tracer une ligne droite on utilise une règle. Une ficelle tendue peut aussi servir à tracer une ligne droite. Le compas permet de tracer des cercles et des arcs. Les lignes servent à construire des figures géométriques. Il faut toujours tracer proprement et droit.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>Règle et ficelle tendue pour les lignes droites, compas pour les cercles.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Ligne droite, ligne courbe, cercle.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Trace lentement et proprement.
</div>
<div style="margin-top:10px;padding:10px;border:1px dashed #a3a3a3;border-radius:10px">
<strong>Instruction affichage</strong> : afficher un bouton "Tracer" qui dessine les exemples avec canvas SVG.
</div>
""".strip(),
        "exercises": [
            short("Quel outil sert à tracer une ligne droite ?", "règle"),
            short("Le compas sert à tracer quoi ?", "cercle"),
            short("Une ficelle tendue fait une ligne…", "droite"),
            qcm("Outil pour cercle", ["règle", "compas", "crayon"], "compas"),
            short("Une ligne peut être droite ou…", "courbe"),
            short("Vrai ou faux : une règle sert à mesurer seulement", "faux"),
            short("Quel outil pour figure ronde ?", "compas"),
            short("Trace une ligne droite", "ligne droite tracée"),
            short("Trace un cercle", "cercle tracé"),
            short("Dessine une ligne courbe", "ligne courbe tracée"),
        ],
    },
    {
        "code": "G2",
        "title": "Les droites parallèles",
        "content": """
<h2 style="color:#0f766e">Les droites parallèles</h2>
<p>Deux droites sont parallèles quand elles ne se croisent jamais même si on les prolonge. La distance entre elles reste toujours la même. On peut les tracer avec une règle. Les rails du train sont un exemple de droites parallèles.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>Deux droites parallèles ne se croisent pas.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Les rails du train.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
La distance reste la même.
</div>
<div style="margin-top:10px;padding:10px;border:1px dashed #a3a3a3;border-radius:10px">
<strong>Instruction affichage</strong> : générer un schéma SVG avec deux droites parallèles.
</div>
""".strip(),
        "exercises": [
            short("Les droites parallèles se croisent-elles ?", "non"),
            short("Exemple réel ?", "rails"),
            short("La distance entre elles change ?", "non"),
            short("Trace deux droites parallèles", "deux droites parallèles tracées"),
            qcm("Parallèles =", ["se croisent", "ne se croisent pas"], "ne se croisent pas"),
            short("Dessine deux lignes parallèles", "deux lignes parallèles dessinées"),
            short("Vrai ou faux : elles se touchent", "faux"),
            short("Complète : elles restent toujours à même ______", "distance"),
            short("Trace avec règle", "tracé à la règle"),
            short("Entoure les droites parallèles (image à générer)", "droites parallèles entourées"),
        ],
    },
    {
        "code": "G3",
        "title": "Généralités sur les angles",
        "content": """
<h2 style="color:#0f766e">Généralités sur les angles</h2>
<p>Un angle est formé par deux lignes qui se rencontrent. Le point où elles se rencontrent s’appelle le sommet. Les angles peuvent être petits ou grands. On observe des angles dans les coins des tables ou des livres. Les angles servent à construire des figures.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>Un angle = 2 lignes + 1 sommet.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Angle d’un livre, d’une table.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Le sommet est le point de rencontre.
</div>
<div style="margin-top:10px;padding:10px;border:1px dashed #a3a3a3;border-radius:10px">
<strong>Instruction affichage</strong> : tracer des angles SVG interactifs.
</div>
""".strip(),
        "exercises": [
            short("Un angle est formé par combien de lignes ?", "2"),
            short("Le point de rencontre s'appelle ?", "sommet"),
            short("Angle peut être petit ou…", "grand"),
            short("Montre un angle dans la classe", "coin de table"),
            short("Trace un angle", "angle tracé"),
            qcm("Sommet =", ["milieu", "bout", "rencontre"], "rencontre"),
            short("Dessine angle ouvert", "angle ouvert dessiné"),
            short("Dessine angle fermé", "angle fermé dessiné"),
            short("Vrai ou faux : un angle est rond", "faux"),
            short("Cite un objet avec angle", "livre"),
        ],
    },
    {
        "code": "G4",
        "title": "Angle droit et droites perpendiculaires",
        "content": """
<h2 style="color:#0f766e">Angle droit et droites perpendiculaires</h2>
<p>Un angle droit mesure exactement 90°. On le reconnaît grâce à l’équerre. Deux droites sont perpendiculaires quand elles forment un angle droit. Les coins d’un cahier sont des angles droits. Les murs d’une maison forment souvent des angles droits.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>Perpendiculaires = angle droit = 90°.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Coin de cahier, mur.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Vérifie avec l’équerre.
</div>
<div style="margin-top:10px;padding:10px;border:1px dashed #a3a3a3;border-radius:10px">
<strong>Instruction affichage</strong> : tracer visuellement le symbole de l’angle droit.
</div>
""".strip(),
        "exercises": [
            short("Angle droit mesure combien ?", "90°"),
            short("Outil pour vérifier ?", "équerre"),
            short("Les droites perpendiculaires forment quoi ?", "angle droit"),
            short("Exemple réel ?", "coin cahier"),
            short("Trace angle droit", "angle droit tracé"),
            qcm("Perpendiculaires =", ["90°", "45°", "10°"], "90°"),
            short("Dessine deux droites perpendiculaires", "droites perpendiculaires dessinées"),
            short("Vrai ou faux : elles se croisent", "vrai"),
            short("Complète : angle droit = ___ degrés", "90"),
            short("Trouve objet angle droit", "mur"),
        ],
    },
    {
        "code": "G5",
        "title": "Dimension d’un rectangle avec périmètre",
        "content": """
<h2 style="color:#0f766e">Dimension d’un rectangle avec périmètre</h2>
<p>Le périmètre d’un rectangle est la longueur totale de son contour. Pour le calculer on additionne tous les côtés. Si on connaît le périmètre et un côté, on peut trouver l’autre. Les rectangles ont deux longueurs égales et deux largeurs égales. Cette règle aide à résoudre des problèmes.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>P = L + L + l + l = 2(L + l)</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Rectangle de côtés 3 et 5 : P = 16.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Le périmètre mesure le contour.
</div>
<div style="margin-top:10px;padding:10px;border:1px dashed #a3a3a3;border-radius:10px">
<strong>Instruction affichage</strong> : afficher un rectangle SVG dynamique.
</div>
""".strip(),
        "exercises": [
            short("Le périmètre mesure quoi ?", "contour"),
            short("Rectangle a combien de côtés ?", "4"),
            short("Deux côtés opposés sont ?", "égaux"),
            short("P = L+L+l+l vrai ou faux", "vrai"),
            short("Si P=20 et L=6 trouve l", "4"),
            qcm("Périmètre =", ["surface", "contour", "aire"], "contour"),
            short("Dessine rectangle", "rectangle dessiné"),
            short("Calcule P rectangle 3 et 5", "16"),
            short("Rectangle a angles ?", "droits"),
            short("Complète formule", "2(L+l)"),
        ],
    },
]


SYSTEME_METRIQUE_LESSONS = [
    {
        "code": "M1",
        "title": "Le calendrier",
        "content": """
<h2 style="color:#0f766e">Le calendrier</h2>
<p>Le calendrier organise le temps. Une année compte 12 mois et environ 365 jours. Une semaine compte 7 jours. Certains mois ont 30 jours, d’autres 31. Février a 28 ou 29 jours. Le calendrier aide à connaître les dates importantes.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>7 jours = 1 semaine ; 12 mois = 1 année.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>14 jours = 2 semaines.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Le calendrier sert à se repérer dans le temps.
</div>
""".strip(),
        "exercises": [
            short("Jours semaine", "7"),
            short("Mois année", "12"),
            short("Février jours", "28"),
            short("Avril jours", "30"),
            short("Décembre numéro", "12"),
            short("14 jours = ? semaines", "2"),
            short("Jour après mardi", "mercredi"),
            short("3 semaines = ? jours", "21"),
            short("Mois après juin", "juillet"),
            short("365 correspond à ?", "année"),
        ],
    },
    {
        "code": "M2",
        "title": "Unités de surface",
        "content": """
<h2 style="color:#0f766e">Unités de surface</h2>
<p>La surface mesure l’espace occupé. L’unité principale est le mètre carré. Les petites surfaces utilisent cm². Les grandes utilisent km². Plus la figure est grande, plus sa surface augmente. On compare les surfaces pour savoir laquelle est plus grande.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>Petite surface : cm² ; grande surface : km² ; unité de base : m².</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>1 m² = 10 000 cm².</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
La surface mesure l’espace d’une figure.
</div>
""".strip(),
        "exercises": [
            short("Unité surface", "m²"),
            short("Petite surface", "cm²"),
            short("Grande surface", "km²"),
            short("1 m² = combien cm²", "10000"),
            short("6 m² > 3 m² vrai ou faux", "vrai"),
            qcm("Grande unité", ["m²", "cm²", "km²"], "km²"),
            short("Carré 1m côté surface", "1 m²"),
            short("10 m² = combien fois 1 m²", "10"),
            short("Plus grand 5m² ou 8m²", "8m²"),
            short("Surface sert à mesurer", "espace"),
        ],
    },
    {
        "code": "M3",
        "title": "Le mètre et le kilomètre",
        "content": """
<h2 style="color:#0f766e">Le mètre et le kilomètre</h2>
<p>Le mètre est l’unité principale de longueur. Le centimètre sert pour petits objets. Le kilomètre sert pour longues distances. 1 m = 100 cm. 1 km = 1000 m. On choisit l’unité adaptée selon ce qu’on mesure.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>1 m = 100 cm et 1 km = 1000 m.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>200 cm = 2 m.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Choisis l’unité adaptée à la taille de l’objet.
</div>
""".strip(),
        "exercises": [
            short("1m = ? cm", "100"),
            short("1km = ? m", "1000"),
            short("Route unité", "km"),
            short("Crayon unité", "cm"),
            short("200 cm = ? m", "2"),
            short("2 km = ? m", "2000"),
            short("Plus long 1km ou 900m", "1km"),
            short("50cm = ? m", "0.5"),
            short("3m = ? cm", "300"),
            short("500m = ? km", "0.5"),
        ],
    },
    {
        "code": "M4",
        "title": "Transvasement et conversion",
        "content": """
<h2 style="color:#0f766e">Transvasement et conversion</h2>
<p>Transvaser signifie verser un liquide d’un récipient à un autre. L’unité principale est le litre. Le millilitre sert pour petites quantités. 1 L = 1000 mL. Les conversions permettent de comparer les quantités.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>1 L = 1000 mL.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>500 mL = 0,5 L ; 2 L = 2000 mL.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Transvaser = verser d’un récipient à un autre.
</div>
""".strip(),
        "exercises": [
            short("1L = ? mL", "1000"),
            short("500mL = ? L", "0.5"),
            short("2L = ? mL", "2000"),
            short("1500mL = ? L", "1.5"),
            short("Plus grand 1L ou 900mL", "1L"),
            short("Demi litre", "0.5L"),
            short("3L = ? mL", "3000"),
            short("250mL = ? L", "0.25"),
            short("Unité liquide", "L"),
            short("Transvaser veut dire", "verser"),
        ],
    },
]


class Command(BaseCommand):
    help = "Remplace les modules CE2 Geometrie et Systeme metrique."

    @transaction.atomic
    def handle(self, *args, **options):
        level = Level.objects.filter(name__iexact="CE2").order_by("id").first()
        if level is None:
            level = Level.objects.create(name="CE2", order=4, category="PRIMARY")

        geo_subjects = Subject.objects.filter(level=level).filter(
            Q(name__iexact="Géométrie") | Q(name__iexact="Geometrie")
        )
        metrique_subjects = Subject.objects.filter(level=level).filter(
            Q(name__iexact="Système métrique") | Q(name__iexact="Systeme metrique")
        )

        target_subjects = Subject.objects.filter(id__in=list(geo_subjects.values_list("id", flat=True)) + list(metrique_subjects.values_list("id", flat=True)))
        target_lessons = Lesson.objects.filter(subject__in=target_subjects)
        Exercise.objects.filter(lesson__in=target_lessons).delete()
        target_lessons.delete()
        target_subjects.delete()

        geometrie = Subject.objects.create(level=level, name="Géométrie")
        systeme = Subject.objects.create(level=level, name="Système métrique")

        lessons_created = 0
        exercises_created = 0

        for lesson_data in GEOMETRIE_LESSONS:
            lesson = Lesson.objects.create(
                title=lesson_data["title"],
                content=lesson_data["content"],
                subject=geometrie,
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
                        curriculum_tag=f"BF_CE2_GEOMETRIE_{lesson_data['code']}_Q{idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        for lesson_data in SYSTEME_METRIQUE_LESSONS:
            lesson = Lesson.objects.create(
                title=lesson_data["title"],
                content=lesson_data["content"],
                subject=systeme,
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
                        curriculum_tag=f"BF_CE2_SYSTEME_METRIQUE_{lesson_data['code']}_Q{idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        self.stdout.write("✔ CE2 Géométrie inséré")
        self.stdout.write("✔ CE2 Système métrique inséré")
        self.stdout.write(f"✔ {lessons_created} leçons créées")
        self.stdout.write(f"✔ {exercises_created} exercices créés")
