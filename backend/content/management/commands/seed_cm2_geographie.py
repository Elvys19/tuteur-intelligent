from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CM2_GEOGRAPHIE"


def short(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


LESSONS = [
    {
        "theme": "SITUATION_BF",
        "title": "Situation géographique du Burkina Faso",
        "content": """
<h2 style="color:#0f766e">Situation géographique du Burkina Faso</h2>
<p>Le Burkina Faso est un pays d’Afrique de l’Ouest sans accès à la mer.</p>
<p>Il est entouré par six pays voisins.</p>
<p>Sa capitale est Ouagadougou.</p>
<p>Le pays se situe dans la zone tropicale.</p>
<p>Sa position influence son climat et ses activités économiques.</p>
""".strip(),
        "exercises": [
            short("Le Burkina est en", "Afrique de l’Ouest"),
            short("Capitale", "Ouagadougou"),
            short("Il a la mer ?", "non"),
            short("Nombre de voisins", "6"),
            short("Zone climatique", "tropicale"),
            short("Pays sans mer =", "enclavé"),
            short("Il est sur quel continent", "Afrique"),
            short("Sa position influence", "climat"),
            short("Vrai/Faux Burkina est en Europe", "faux"),
            short("Il est entouré de", "pays"),
        ],
    },
    {
        "theme": "RELIEF_BF",
        "title": "Relief du Burkina Faso",
        "content": """
<h2 style="color:#0f766e">Relief du Burkina Faso</h2>
<p>Le relief du Burkina Faso est surtout plat.</p>
<p>On y trouve des plateaux et quelques collines.</p>
<p>Il n’y a pas de hautes montagnes.</p>
<p>Cette forme du relief facilite l’agriculture et la construction des routes.</p>
<p>Le relief influence aussi les cours d’eau.</p>
""".strip(),
        "exercises": [
            short("Relief =", "forme sol"),
            short("Le Burkina est surtout", "plat"),
            short("On trouve", "plateaux"),
            short("Il y a montagnes ?", "non"),
            short("Relief aide", "agriculture"),
            short("Les collines sont", "petites hauteurs"),
            short("Vrai/Faux relief montagneux", "faux"),
            short("Relief influence", "rivières"),
            short("Plateau =", "terrain élevé plat"),
            short("Relief du Burkina est", "simple"),
        ],
    },
    {
        "theme": "COURS_EAU",
        "title": "Les cours d’eau",
        "content": """
<h2 style="color:#0f766e">Les cours d’eau</h2>
<p>Le Burkina Faso possède plusieurs cours d’eau appelés fleuves et rivières.</p>
<p>Les principaux sont le Mouhoun, le Nakambé et le Nazinon.</p>
<p>Ils servent à l’agriculture et à l’élevage.</p>
<p>Ils sont importants pour la vie humaine et animale.</p>
<p>L’eau est une ressource vitale.</p>
""".strip(),
        "exercises": [
            short("Un cours d’eau est", "rivière"),
            short("Fleuve connu", "Mouhoun"),
            short("L’eau sert à", "vivre"),
            short("Les rivières aident", "agriculture"),
            short("Vrai/Faux eau inutile", "faux"),
            short("Les fleuves sont", "grands cours d’eau"),
            short("Les animaux ont besoin", "eau"),
            short("Complète eau = ressource ______", "vitale"),
            short("Les rivières irriguent", "champs"),
            short("L’eau est", "importante"),
        ],
    },
    {
        "theme": "CLIMAT_VEGETATION",
        "title": "Climat et végétation",
        "content": """
<h2 style="color:#0f766e">Climat et végétation</h2>
<p>Le Burkina Faso a un climat tropical avec deux saisons : saison sèche et saison pluvieuse.</p>
<p>La végétation varie selon les régions.</p>
<p>On trouve la savane, les herbes et les arbres.</p>
<p>La pluie permet aux plantes de pousser.</p>
<p>Le climat influence les cultures agricoles.</p>
""".strip(),
        "exercises": [
            short("Nombre saisons", "2"),
            short("Climat", "tropical"),
            short("Saison pluie =", "hivernage"),
            short("Végétation =", "plantes"),
            short("Vrai/Faux climat n’influence pas cultures", "faux"),
            short("Savane =", "type végétation"),
            short("Les plantes ont besoin", "pluie"),
            short("Saisons", "sèche/pluvieuse"),
            short("Climat influence", "agriculture"),
            short("Burkina est zone", "chaude"),
        ],
    },
    {
        "theme": "ORGANISATION_ADMIN",
        "title": "Organisation administrative",
        "content": """
<h2 style="color:#0f766e">Organisation administrative</h2>
<p>Le Burkina Faso est organisé en régions, provinces, départements et communes.</p>
<p>Cette organisation permet de mieux administrer le pays.</p>
<p>Chaque niveau a des responsables.</p>
<p>Cela facilite la gestion du territoire.</p>
<p>L’administration aide au développement local.</p>
""".strip(),
        "exercises": [
            short("Niveau le plus grand", "région"),
            short("Petite division", "commune"),
            short("Organisation sert à", "gérer"),
            short("Responsables dirigent", "zones"),
            short("Vrai/Faux pays sans divisions", "faux"),
            short("Département est", "subdivision"),
            short("Provinces appartiennent", "régions"),
            short("Complète administration aide ______", "développement"),
            short("Les communes sont", "locales"),
            short("Organisation permet", "ordre"),
        ],
    },
    {
        "theme": "AGRICULTURE_ELEVAGE",
        "title": "Agriculture et élevage",
        "content": """
<h2 style="color:#0f766e">Agriculture et élevage</h2>
<p>L’agriculture est une activité principale au Burkina Faso.</p>
<p>On cultive le mil, le maïs, le sorgho et le coton.</p>
<p>L’élevage concerne les bovins, moutons et volailles.</p>
<p>Ces activités nourrissent la population.</p>
<p>Elles sont importantes pour l’économie.</p>
""".strip(),
        "exercises": [
            short("Culture vivrière", "mil"),
            short("Culture de rente", "coton"),
            short("Élevage =", "animaux"),
            short("L’agriculture nourrit", "population"),
            short("Vrai/Faux coton est animal", "faux"),
            short("Les moutons sont", "bétail"),
            short("Les cultures poussent dans", "champs"),
            short("Agriculture est", "activité"),
            short("Économie dépend", "agriculture"),
            short("Le sorgho est", "céréale"),
        ],
    },
    {
        "theme": "COMMERCE_MINES_INDUSTRIE",
        "title": "Commerce, mines et industrie",
        "content": """
<h2 style="color:#0f766e">Commerce, mines et industrie</h2>
<p>Le Burkina Faso développe le commerce, l’industrie et l’exploitation minière.</p>
<p>L’or est la principale richesse minière.</p>
<p>Le commerce permet l’échange de produits.</p>
<p>L’industrie transforme les matières premières.</p>
<p>Ces secteurs participent au développement économique.</p>
""".strip(),
        "exercises": [
            short("Mine principale", "or"),
            short("Commerce =", "échange"),
            short("Industrie transforme", "matières"),
            short("Vrai/Faux mines produisent vêtements", "faux"),
            short("L’or est", "richesse"),
            short("Les produits sont", "vendus"),
            short("L’industrie fabrique", "objets"),
            short("Complète commerce aide ______", "économie"),
            short("Les mines creusent", "sol"),
            short("Secteurs développent", "pays"),
        ],
    },
    {
        "theme": "AFRIQUE_GENERALITES",
        "title": "Afrique : généralités",
        "content": """
<h2 style="color:#0f766e">Afrique : généralités</h2>
<p>L’Afrique est le deuxième plus grand continent du monde.</p>
<p>Elle compte de nombreux pays et peuples.</p>
<p>Elle possède des climats variés.</p>
<p>Ses ressources naturelles sont nombreuses.</p>
<p>L’Afrique est un continent riche et diversifié.</p>
""".strip(),
        "exercises": [
            short("Afrique est", "continent"),
            short("Elle est numéro", "2 taille"),
            short("Elle a", "pays"),
            short("Vrai/Faux Afrique est petite", "faux"),
            short("Elle possède", "ressources"),
            short("Continents sont", "grandes terres"),
            short("Afrique a", "climats variés"),
            short("Elle est riche en", "nature"),
            short("Les habitants sont", "peuples"),
            short("Afrique est", "grande"),
        ],
    },
    {
        "theme": "REGIONS_AFRIQUE",
        "title": "Les régions d’Afrique",
        "content": """
<h2 style="color:#0f766e">Les régions d’Afrique</h2>
<p>L’Afrique est divisée en plusieurs régions : Ouest, Centre, Nord, Est et Sud.</p>
<p>Chaque région a ses caractéristiques.</p>
<p>Les cultures et climats diffèrent.</p>
<p>Cette division aide à mieux étudier le continent.</p>
<p>Elle facilite aussi la localisation.</p>
""".strip(),
        "exercises": [
            short("Afrique a combien régions principales", "5"),
            short("Une région", "Afrique Ouest"),
            short("Les régions diffèrent par", "climat"),
            short("Vrai/Faux toutes identiques", "faux"),
            short("Division sert à", "comprendre"),
            short("Nord est", "région"),
            short("Centre est", "région"),
            short("Complète régions aident à ______", "situer"),
            short("Sud est", "région"),
            short("Les régions ont", "différences"),
        ],
    },
]


class Command(BaseCommand):
    help = "Remplace le contenu CM2 > Géographie (leçons + exercices)."

    def _safe_write(self, message):
        try:
            self.stdout.write(message)
        except UnicodeEncodeError:
            self.stdout.write(
                message.replace("✔", "[OK]")
                .replace("à", "a")
                .replace("é", "e")
                .replace("è", "e")
            )

    @transaction.atomic
    def handle(self, *args, **options):
        level = Level.objects.filter(name__iexact="CM2").order_by("id").first()
        if level is None:
            level = Level.objects.create(name="CM2", order=6, category="PRIMARY")
        else:
            updates = []
            if level.name != "CM2":
                level.name = "CM2"
                updates.append("name")
            if level.category != "PRIMARY":
                level.category = "PRIMARY"
                updates.append("category")
            if updates:
                level.save(update_fields=updates)

        target_subjects = Subject.objects.filter(level=level, name__iexact="Géographie")
        variant_subjects = Subject.objects.filter(level=level, name__iexact="Geographie")

        lessons_qs = Lesson.objects.filter(subject__in=(target_subjects | variant_subjects))
        Exercise.objects.filter(lesson__in=lessons_qs).delete()
        lessons_qs.delete()
        variant_subjects.delete()

        subject, created = Subject.objects.get_or_create(level=level, name="Géographie")
        if not created:
            Exercise.objects.filter(lesson__subject=subject).delete()
            Lesson.objects.filter(subject=subject).delete()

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

        self._safe_write(self.style.SUCCESS("✔ Géographie CM2 mise à jour"))
        self._safe_write(f"✔ {lessons_created} leçons insérées")
        self._safe_write(f"✔ {exercises_created} exercices insérés")
