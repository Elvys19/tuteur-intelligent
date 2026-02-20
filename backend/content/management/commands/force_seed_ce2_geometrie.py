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


LESSONS = [
    {
        "theme": "LIGNES",
        "title": "Les lignes : usage de la règle, de la ficelle, du compas",
        "content": """
<h2 style="color:#0f766e;">Les lignes et les outils</h2>
<p>En géométrie, on trace des <mark>lignes droites</mark> et des <mark>lignes courbes</mark>.</p>
<ul>
  <li><b>La règle</b> sert à tracer une droite bien <span style="color:#2563eb;font-weight:700;">alignée</span>.</li>
  <li><b>La ficelle</b> peut aider à vérifier si une ligne est bien droite entre deux points.</li>
  <li><b>Le compas</b> sert à tracer des <span style="color:#f97316;font-weight:700;">cercles</span> et des arcs de cercle.</li>
</ul>
<p><b>À retenir :</b> pour tracer, on choisit d’abord les points, puis on utilise l’outil adapté.</p>
<p style="color:#334155;"><i>Exemple tracé : une droite AB et un cercle de centre O.</i></p>

<!-- SVG DEMO -->
<svg width="320" height="160" viewBox="0 0 320 160" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:6px;">
  <text x="12" y="20" font-size="12" fill="#0f172a">Droite AB</text>
  <line x1="40" y1="50" x2="280" y2="50" stroke="#2563eb" stroke-width="3"/>
  <circle cx="40" cy="50" r="4" fill="#0f172a"/>
  <circle cx="280" cy="50" r="4" fill="#0f172a"/>
  <text x="30" y="70" font-size="12" fill="#0f172a">A</text>
  <text x="276" y="70" font-size="12" fill="#0f172a">B</text>

  <text x="12" y="98" font-size="12" fill="#0f172a">Cercle (centre O)</text>
  <circle cx="160" cy="120" r="28" stroke="#f97316" stroke-width="3" fill="none"/>
  <circle cx="160" cy="120" r="4" fill="#0f172a"/>
  <text x="168" y="124" font-size="12" fill="#0f172a">O</text>
</svg>
""".strip(),
        "exercises": [
            short("Quel outil utilise-t-on pour tracer une droite ?", "La règle"),
            short("Quel outil utilise-t-on pour tracer un cercle ?", "Le compas"),
            qcm("Une ligne courbe est...", ["toujours droite", "pas droite", "toujours horizontale"], "pas droite"),
            qcm("La règle sert surtout à...", ["tracer des cercles", "tracer des droites", "mesurer la masse"], "tracer des droites"),
            short("Comment s’appellent les extrémités d’une droite tracée entre deux points ?", "des points"),
            qcm("La ficelle peut aider à...", ["vérifier l’alignement", "couper du papier", "écrire"], "vérifier l’alignement"),
            short("Donne un exemple de ligne courbe.", "un cercle"),
            qcm("Le compas sert à tracer...", ["des arcs", "des triangles seulement", "des carrés seulement"], "des arcs"),
            short("Avant de tracer, que choisit-on d’abord ?", "les points"),
            qcm("Une droite se trace mieux avec...", ["règle", "gomme", "ciseaux"], "règle"),
        ],
    },
    {
        "theme": "PARALLELES",
        "title": "Les droites parallèles",
        "content": """
<h2 style="color:#0f766e;">Les droites parallèles</h2>
<p>Deux droites sont <mark>parallèles</mark> quand elles ne se rencontrent <b>jamais</b>, même si on les prolonge.</p>
<p>La distance entre deux droites parallèles reste <span style="color:#2563eb;font-weight:700;">toujours la même</span>.</p>
<ul>
  <li>Exemple : les rails d’un train.</li>
  <li>On note souvent : (d1) // (d2).</li>
</ul>
<p><b>Astuce :</b> pour vérifier, on peut mesurer la distance en plusieurs endroits.</p>

<svg width="320" height="160" viewBox="0 0 320 160" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:6px;">
  <text x="12" y="20" font-size="12" fill="#0f172a">d1 // d2</text>
  <line x1="40" y1="50" x2="280" y2="50" stroke="#16a34a" stroke-width="4"/>
  <line x1="40" y1="100" x2="280" y2="100" stroke="#16a34a" stroke-width="4"/>
  <line x1="160" y1="50" x2="160" y2="100" stroke="#f97316" stroke-width="3" stroke-dasharray="6 4"/>
  <text x="168" y="80" font-size="12" fill="#f97316">même distance</text>
</svg>
""".strip(),
        "exercises": [
            short("Définis des droites parallèles.", "Deux droites qui ne se rencontrent jamais"),
            qcm("Les rails d’un train sont...", ["sécants", "parallèles", "courbes"], "parallèles"),
            qcm("Si on prolonge des droites parallèles, elles...", ["se coupent", "ne se coupent pas", "deviennent courbes"], "ne se coupent pas"),
            short("Quelle propriété garde la distance entre deux parallèles ?", "Elle reste la même"),
            qcm("On note souvent les parallèles avec...", ["⊥", "//", "="], "//"),
            short("Donne un exemple de parallèles dans la classe.", "les bords opposés du tableau"),
            qcm("Deux droites qui se coupent sont...", ["parallèles", "sécantes", "égales"], "sécantes"),
            short("Pour vérifier des parallèles, on peut...", "mesurer la distance en plusieurs endroits"),
            qcm("Deux droites parallèles ont...", ["une distance variable", "une distance constante", "aucune distance"], "une distance constante"),
            short("Comment appelle-t-on deux droites qui ne se rencontrent pas ?", "parallèles"),
        ],
    },
    {
        "theme": "ANGLES",
        "title": "Généralités sur les angles",
        "content": """
<h2 style="color:#0f766e;">Les angles</h2>
<p>Un <mark>angle</mark> est formé par deux demi-droites qui partent du même point, appelé <b>sommet</b>.</p>
<p>On mesure un angle en <span style="color:#2563eb;font-weight:700;">degrés (°)</span> avec un rapporteur.</p>
<ul>
  <li>Angle <b>aigu</b> : plus petit que 90°</li>
  <li>Angle <b>droit</b> : exactement 90°</li>
  <li>Angle <b>obtus</b> : plus grand que 90°</li>
</ul>
<p><b>À retenir :</b> le sommet est le point commun des deux côtés de l’angle.</p>

<svg width="320" height="170" viewBox="0 0 320 170" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:6px;">
  <text x="12" y="20" font-size="12" fill="#0f172a">Angle (sommet O)</text>
  <line x1="160" y1="120" x2="70" y2="70" stroke="#2563eb" stroke-width="4"/>
  <line x1="160" y1="120" x2="260" y2="80" stroke="#2563eb" stroke-width="4"/>
  <circle cx="160" cy="120" r="4" fill="#0f172a"/>
  <text x="168" y="124" font-size="12" fill="#0f172a">O</text>
  <path d="M160 120 A30 30 0 0 1 188 108" stroke="#f97316" stroke-width="4" fill="none"/>
  <text x="190" y="112" font-size="12" fill="#f97316">angle</text>
</svg>
""".strip(),
        "exercises": [
            short("Comment s’appelle le point commun des deux côtés d’un angle ?", "le sommet"),
            qcm("On mesure un angle en...", ["cm", "°", "kg"], "°"),
            short("Quel instrument sert à mesurer un angle ?", "le rapporteur"),
            qcm("Un angle droit vaut...", ["45°", "90°", "180°"], "90°"),
            qcm("Un angle aigu est...", ["<90°", ">90°", "=180°"], "<90°"),
            qcm("Un angle obtus est...", ["<90°", "=90°", ">90°"], ">90°"),
            short("Cite 3 types d’angles.", "aigu, droit, obtus"),
            qcm("Le sommet est...", ["une ligne", "un point", "un cercle"], "un point"),
            short("Si un angle fait 100°, il est...", "obtus"),
            short("Si un angle fait 60°, il est...", "aigu"),
        ],
    },
    {
        "theme": "PERPENDICULAIRES",
        "title": "L'angle droit et les droites perpendiculaires",
        "content": """
<h2 style="color:#0f766e;">Angle droit et perpendiculaires</h2>
<p>Deux droites sont <mark>perpendiculaires</mark> quand elles se coupent en formant un <b>angle droit</b> (90°).</p>
<p>On peut vérifier l’angle droit avec une <span style="color:#2563eb;font-weight:700;">équerre</span>.</p>
<ul>
  <li>Notation : (d1) ⟂ (d2)</li>
  <li>Exemple : un coin de cahier (horizontal et vertical).</li>
</ul>
<p><b>Astuce :</b> si l’équerre s’ajuste parfaitement, c’est un angle droit.</p>

<svg width="320" height="170" viewBox="0 0 320 170" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:6px;">
  <text x="12" y="20" font-size="12" fill="#0f172a">d1 ⟂ d2 (90°)</text>
  <line x1="80" y1="110" x2="260" y2="110" stroke="#16a34a" stroke-width="5"/>
  <line x1="170" y1="40" x2="170" y2="150" stroke="#16a34a" stroke-width="5"/>
  <rect x="170" y="110" width="24" height="24" fill="none" stroke="#f97316" stroke-width="4"/>
</svg>
""".strip(),
        "exercises": [
            short("Quand dit-on que deux droites sont perpendiculaires ?", "Quand elles se coupent en formant un angle droit"),
            qcm("Angle droit =", ["60°", "90°", "120°"], "90°"),
            short("Quel outil sert à vérifier un angle droit ?", "une équerre"),
            qcm("Le symbole de perpendiculaire est...", ["//", "⊥", "°"], "⊥"),
            qcm("Deux droites perpendiculaires sont...", ["toujours parallèles", "toujours sécantes", "toujours courbes"], "toujours sécantes"),
            short("Donne un exemple d’angle droit à la maison.", "un coin de table"),
            qcm("Si deux droites font 90°, elles sont...", ["parallèles", "perpendiculaires", "égales"], "perpendiculaires"),
            short("Comment s’appelle l’angle formé par des perpendiculaires ?", "un angle droit"),
            qcm("Une équerre sert surtout en...", ["géométrie", "orthographe", "musique"], "géométrie"),
            short("Complète: (d1) ⟂ (d2) signifie que...", "d1 est perpendiculaire à d2"),
        ],
    },
    {
        "theme": "RECTANGLE_PERIMETRE",
        "title": "Calcul d'une dimension du rectangle à partir de son périmètre",
        "content": """
<h2 style="color:#0f766e;">Rectangle et périmètre</h2>
<p>Le <mark>périmètre</mark> d’un rectangle est la longueur du tour.</p>
<p>Formule : <span style="color:#2563eb;font-weight:700;">P = 2 × (L + l)</span> (L = longueur, l = largeur).</p>
<p>Si on connaît P et L, on peut trouver l :</p>
<ul>
  <li>On calcule d’abord : <b>L + l = P ÷ 2</b></li>
  <li>Puis : <b>l = (P ÷ 2) − L</b></li>
</ul>
<p><b>À retenir :</b> on divise d’abord le périmètre par 2.</p>

<svg width="320" height="170" viewBox="0 0 320 170" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:6px;">
  <text x="12" y="20" font-size="12" fill="#0f172a">Rectangle: L et l</text>
  <rect x="70" y="50" width="180" height="90" fill="none" stroke="#2563eb" stroke-width="4"/>
  <text x="150" y="45" font-size="12" fill="#16a34a">L</text>
  <text x="55" y="100" font-size="12" fill="#f97316">l</text>
  <line x1="70" y1="45" x2="250" y2="45" stroke="#16a34a" stroke-width="3" stroke-dasharray="6 4"/>
  <line x1="55" y1="50" x2="55" y2="140" stroke="#f97316" stroke-width="3" stroke-dasharray="6 4"/>
</svg>
""".strip(),
        "exercises": [
            short("Donne la formule du périmètre du rectangle.", "P = 2 × (L + l)"),
            short("Si P=20 cm et L=6 cm, trouve l.", "4"),
            short("Si P=30 cm et l=5 cm, trouve L.", "10"),
            qcm("On calcule d’abord...", ["P×2", "P÷2", "L÷2"], "P÷2"),
            short("Si P=18 cm et L=4 cm, trouve l.", "5"),
            short("Si P=40 cm et L=12 cm, trouve l.", "8"),
            qcm("Le périmètre est...", ["le tour", "la surface", "la hauteur"], "le tour"),
            short("Si L=7 cm et l=3 cm, trouve P.", "20"),
            short("Si L=9 cm et l=1 cm, trouve P.", "20"),
            qcm("Si P=2×(L+l), alors (L+l)=", ["P×2", "P÷2", "P−2"], "P÷2"),
        ],
    },
]


class Command(BaseCommand):
    help = "Purge CE2/Géométrie puis recrée 5 leçons et 50 exercices." 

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

        subjects_qs = Subject.objects.filter(level=level).filter(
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
            for idx, ex in enumerate(lesson_data["exercises"], start=1):
                difficulty = 1 if idx <= 3 else (2 if idx <= 7 else 3)
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=ex["type"],
                        question=ex["question"],
                        choices_json=ex["choices_json"],
                        correct_answer=ex["correct_answer"],
                        difficulty=difficulty,
                        curriculum_tag=f"BF_CE2_GEOMETRIE_{lesson_data['theme']}_Q{idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        self.stdout.write(self.style.SUCCESS("CE2 > Géométrie régénéré avec succès."))
        self.stdout.write(f"nb_lecons_creees={lessons_created}")
        self.stdout.write(f"nb_exercices_crees={exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
