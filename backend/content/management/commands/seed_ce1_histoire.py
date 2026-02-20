from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CE1_HISTOIRE"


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
        "theme": "JOURNEE",
        "title": "La journée",
        "content": """
<h2 style="color:#0f766e">La journée</h2>
<p>Une journée dure 24 heures.</p>
<p>Elle se compose du matin, du midi, de l’après-midi et du soir.</p>
<p>Chaque moment a des activités différentes.</p>
<p>On utilise l’horloge pour se repérer dans la journée.</p>
<p>Bien organiser sa journée aide à mieux apprendre.</p>
""".strip(),
        "exercises": [
            qcm("Une journée dure...", ["12 heures", "24 heures", "48 heures"], "24 heures"),
            short("Cite deux moments de la journée.", "matin et soir"),
            short("Que fait-on souvent le matin ?", "se préparer"),
            qcm("L’après-midi vient après...", ["le soir", "le midi", "la nuit"], "le midi"),
            short("Activité d'application : organise ta journée en 4 moments.", "organisation correcte"),
            short("Question de compréhension : pourquoi faut-il s’organiser ?", "pour mieux apprendre"),
            short("Activité de dessin : dessine une horloge et indique midi.", "dessin réalisé"),
            qcm("Le soir vient avant...", ["la nuit", "le matin", "midi"], "la nuit"),
            short("Question ouverte : que fais-tu le soir ?", "réponse personnelle"),
            short("Complète : Une journée a ______ heures.", "24"),
        ],
    },
    {
        "theme": "JOUR_NUIT",
        "title": "Le jour et la nuit",
        "content": """
<h2 style="color:#0f766e">Le jour et la nuit</h2>
<p>Le jour est la période éclairée par le Soleil.</p>
<p>La nuit est la période sombre.</p>
<p>L’alternance jour/nuit est due à la rotation de la Terre.</p>
<p>Le jour, on travaille souvent; la nuit, on se repose.</p>
<p>Ce cycle se répète chaque 24 heures.</p>
""".strip(),
        "exercises": [
            qcm("Le jour est éclairé par...", ["la Lune", "le Soleil", "les étoiles"], "le Soleil"),
            short("La nuit est-elle claire ou sombre ?", "sombre"),
            short("Pourquoi y a-t-il le jour et la nuit ?", "rotation de la Terre"),
            qcm("Le cycle jour/nuit dure...", ["12 h", "24 h", "48 h"], "24 h"),
            short("Activité de dessin : dessine le Soleil et la Lune.", "dessin réalisé"),
            short("Question ouverte : que fais-tu la nuit ?", "réponse personnelle"),
            short("Question de compréhension : que fait-on souvent le jour ?", "travailler"),
            qcm("La nuit vient après...", ["le matin", "le jour", "midi"], "le jour"),
            short("Activité d'application : classe ces mots (jour/nuit): dormir, école.", "dormir=nuit, école=jour"),
            short("Complète : Le ______ éclaire le jour.", "Soleil"),
        ],
    },
    {
        "theme": "ANNEE",
        "title": "L'année",
        "content": """
<h2 style="color:#0f766e">L'année</h2>
<p>Une année compte 12 mois.</p>
<p>Elle dure environ 365 jours.</p>
<p>Les mois sont regroupés en saisons.</p>
<p>On utilise le calendrier pour suivre l’année.</p>
<p>Connaître les mois aide à se repérer dans le temps.</p>
""".strip(),
        "exercises": [
            qcm("Une année a...", ["10 mois", "12 mois", "15 mois"], "12 mois"),
            short("Combien de jours a une année ?", "365"),
            short("Quel outil aide à suivre l’année ?", "calendrier"),
            qcm("Les mois sont regroupés en...", ["heures", "saisons", "minutes"], "saisons"),
            short("Question ouverte : cite 3 mois de l’année.", "janvier, février, mars"),
            short("Activité de dessin : dessine un calendrier d’un mois.", "dessin réalisé"),
            short("Question de compréhension : pourquoi apprendre les mois ?", "se repérer dans le temps"),
            qcm("Une année est plus longue qu’un...", ["mois", "siècle", "décennie"], "mois"),
            short("Activité d'application : écris ton mois de naissance.", "réponse personnelle"),
            short("Complète : 1 année = ______ mois.", "12"),
        ],
    },
    {
        "theme": "DIZAINE_ANNEES",
        "title": "La dizaine d'années",
        "content": """
<h2 style="color:#0f766e">La dizaine d'années</h2>
<p>Une dizaine d’années s’appelle une décennie.</p>
<p>Une décennie dure 10 ans.</p>
<p>On utilise cette unité pour parler du temps long.</p>
<p>Plusieurs décennies forment un siècle.</p>
<p>Cette notion aide à comprendre l’histoire.</p>
""".strip(),
        "exercises": [
            qcm("Une dizaine d’années =", ["1 an", "10 ans", "100 ans"], "10 ans"),
            short("Comment s’appelle 10 ans ?", "décennie"),
            short("Combien de décennies dans 20 ans ?", "2"),
            qcm("Plusieurs décennies forment un...", ["mois", "siècle", "jour"], "siècle"),
            short("Question ouverte : que peux-tu faire en 10 ans ?", "réponse personnelle"),
            short("Activité d'application : complète 1990-2000 = ___ ans", "10"),
            short("Question de compréhension : pourquoi utiliser la décennie ?", "mesurer le temps long"),
            qcm("Une décennie est plus longue qu’une...", ["année", "siècle", "ère"], "année"),
            short("Activité de dessin : trace une frise de 10 ans.", "dessin réalisé"),
            short("Complète : 1 décennie = ______ ans.", "10"),
        ],
    },
    {
        "theme": "EVENEMENT",
        "title": "Un événement",
        "content": """
<h2 style="color:#0f766e">Un événement</h2>
<p>Un événement est un fait important qui se produit à une date.</p>
<p>Il peut être personnel, local ou national.</p>
<p>Les événements marquent l’histoire des personnes et des peuples.</p>
<p>On peut classer les événements dans l’ordre du temps.</p>
<p>Les dates aident à se souvenir des événements.</p>
""".strip(),
        "exercises": [
            qcm("Un événement est...", ["un objet", "un fait important", "un lieu"], "un fait important"),
            short("Un événement a souvent une...", "date"),
            short("Donne un exemple d’événement personnel.", "anniversaire"),
            qcm("Les dates servent à...", ["oublier", "se souvenir", "dessiner"], "se souvenir"),
            short("Question de compréhension : pourquoi classer les événements ?", "comprendre l’ordre du temps"),
            short("Activité d'application : range ces mots (hier, aujourd’hui, demain).", "hier-aujourd’hui-demain"),
            short("Activité de dessin : dessine un événement de ta vie.", "dessin réalisé"),
            qcm("Un événement national concerne...", ["une famille", "tout un pays", "un animal"], "tout un pays"),
            short("Question ouverte : quel événement t’a marqué ?", "réponse personnelle"),
            short("Complète : Un événement est lié à une ______.", "date"),
        ],
    },
    {
        "theme": "HISTOIRE",
        "title": "L'histoire",
        "content": """
<h2 style="color:#0f766e">L'histoire</h2>
<p>L’histoire est l’étude du passé.</p>
<p>Elle aide à comprendre comment vivaient les hommes autrefois.</p>
<p>Les historiens utilisent des traces (objets, écrits, monuments).</p>
<p>L’histoire permet de connaître les grands événements.</p>
<p>Connaître l’histoire aide à mieux comprendre le présent.</p>
""".strip(),
        "exercises": [
            qcm("L’histoire étudie...", ["le futur", "le passé", "les rêves"], "le passé"),
            short("Qui étudie l’histoire ?", "historien"),
            short("Donne une trace du passé.", "monument"),
            qcm("L’histoire aide à comprendre...", ["le présent", "la météo", "la musique"], "le présent"),
            short("Question ouverte : pourquoi apprendre l’histoire ?", "comprendre le passé"),
            short("Question de compréhension : cite une source historique.", "objet ancien"),
            short("Activité d'application : classe ancien/récent (charrette, voiture).", "charrette ancien, voiture récent"),
            qcm("Un monument ancien est une...", ["trace", "erreur", "blague"], "trace"),
            short("Activité de dessin : dessine un objet ancien.", "dessin réalisé"),
            short("Complète : L’histoire est l’étude du ______.", "passé"),
        ],
    },
    {
        "theme": "PIERRE_TAILLEE_POLIE",
        "title": "De la pierre taillée à la pierre polie",
        "content": """
<h2 style="color:#0f766e">De la pierre taillée à la pierre polie</h2>
<p>Au début, les hommes utilisaient la pierre taillée.</p>
<p>Plus tard, ils ont appris à polir la pierre pour fabriquer de meilleurs outils.</p>
<p>Les outils en pierre polie étaient plus solides et efficaces.</p>
<p>Ce changement a amélioré la vie quotidienne.</p>
<p>Il marque une étape importante de la préhistoire.</p>
""".strip(),
        "exercises": [
            qcm("Au début, on utilisait la pierre...", ["polie", "taillée", "fondue"], "taillée"),
            short("La pierre polie donne des outils plus...", "efficaces"),
            short("Cette évolution appartient à la...", "préhistoire"),
            qcm("Polir la pierre sert à la rendre...", ["plus brute", "meilleure", "invisible"], "meilleure"),
            short("Question de compréhension : pourquoi changer d’outils ?", "mieux travailler"),
            short("Activité d'application : compare pierre taillée / pierre polie.", "polie plus lisse"),
            short("Activité de dessin : dessine un outil en pierre.", "dessin réalisé"),
            qcm("Les outils en pierre polie sont...", ["moins utiles", "plus utiles", "identiques"], "plus utiles"),
            short("Question ouverte : quel outil ancien connais-tu ?", "hache en pierre"),
            short("Complète : Pierre ______ puis pierre polie.", "taillée"),
        ],
    },
    {
        "theme": "DECOUVERTE_FEU",
        "title": "L'homme découvre le feu",
        "content": """
<h2 style="color:#0f766e">L'homme découvre le feu</h2>
<p>La découverte du feu a changé la vie des hommes.</p>
<p>Le feu sert à se chauffer, cuire les aliments et se protéger.</p>
<p>Il a permis de vivre dans des régions plus froides.</p>
<p>Le feu a aussi aidé à fabriquer certains outils.</p>
<p>C’est une grande avancée de la préhistoire.</p>
""".strip(),
        "exercises": [
            qcm("Le feu sert à...", ["refroidir", "chauffer", "effacer"], "chauffer"),
            short("Le feu permet de cuire les...", "aliments"),
            short("La découverte du feu est une grande...", "avancée"),
            qcm("Le feu aide aussi à se...", ["cacher", "protéger", "perdre"], "protéger"),
            short("Question de compréhension : pourquoi le feu est important ?", "il aide à vivre"),
            short("Activité d'application : cite 2 usages du feu.", "chauffer et cuire"),
            short("Activité de dessin : dessine un feu de camp en sécurité.", "dessin réalisé"),
            qcm("Le feu appartient surtout à la...", ["préhistoire", "géographie", "musique"], "préhistoire"),
            short("Question ouverte : que faut-il faire avec le feu ?", "être prudent"),
            short("Complète : Le feu aide à ______ les aliments.", "cuire"),
        ],
    },
    {
        "theme": "OUTILS_MODERNES",
        "title": "Les outils modernes",
        "content": """
<h2 style="color:#0f766e">Les outils modernes</h2>
<p>Les outils modernes sont fabriqués avec des matériaux solides.</p>
<p>Ils facilitent le travail à la maison, à l’école et dans les métiers.</p>
<p>Ils sont souvent plus précis que les outils anciens.</p>
<p>On trouve des outils manuels et des outils électriques.</p>
<p>Il faut les utiliser correctement pour rester en sécurité.</p>
""".strip(),
        "exercises": [
            qcm("Les outils modernes sont souvent...", ["plus précis", "plus faibles", "inutiles"], "plus précis"),
            short("Donne un exemple d’outil moderne.", "tournevis"),
            short("Les outils modernes facilitent le...", "travail"),
            qcm("Il existe des outils manuels et...", ["électriques", "invisibles", "anciens"], "électriques"),
            short("Question de compréhension : pourquoi suivre les règles d’usage ?", "sécurité"),
            short("Activité d'application : associe outil et usage (marteau/clou).", "marteau pour enfoncer"),
            short("Activité de dessin : dessine un outil moderne.", "dessin réalisé"),
            qcm("Un outil moderne bien utilisé est...", ["dangereux", "utile", "cassé"], "utile"),
            short("Question ouverte : quel outil vois-tu à la maison ?", "réponse personnelle"),
            short("Complète : Les outils modernes aident à ______.", "travailler"),
        ],
    },
    {
        "theme": "ARMES_ANCESTRES",
        "title": "Les armes de nos ancêtres",
        "content": """
<h2 style="color:#0f766e">Les armes de nos ancêtres</h2>
<p>Nos ancêtres utilisaient des armes simples pour se défendre et chasser.</p>
<p>Par exemple : lance, arc, flèche, sagaie.</p>
<p>Ces armes étaient fabriquées avec du bois, de la pierre ou du métal.</p>
<p>Elles demandaient de l’adresse et de la force.</p>
<p>Aujourd’hui, elles sont surtout étudiées pour comprendre l’histoire.</p>
""".strip(),
        "exercises": [
            qcm("Une arme ancienne est...", ["arc", "avion", "ordinateur"], "arc"),
            short("Cite une arme des ancêtres.", "lance"),
            short("Ces armes servaient à se...", "défendre"),
            qcm("Les ancêtres utilisaient aussi les armes pour...", ["chasser", "imprimer", "nager"], "chasser"),
            short("Question de compréhension : avec quoi fabriquaient-ils ces armes ?", "bois et pierre"),
            short("Activité d'application : classe ancien/moderne (arc, fusil).", "arc ancien, fusil moderne"),
            short("Activité de dessin : dessine un arc et une flèche.", "dessin réalisé"),
            qcm("Ces armes font partie de notre...", ["histoire", "météo", "orthographe"], "histoire"),
            short("Question ouverte : pourquoi les étudier ?", "comprendre le passé"),
            short("Complète : Lance, arc et flèche sont des armes ______.", "anciennes"),
        ],
    },
    {
        "theme": "ARMES_MODERNES",
        "title": "Les armes modernes",
        "content": """
<h2 style="color:#0f766e">Les armes modernes</h2>
<p>Les armes modernes sont plus puissantes que les armes anciennes.</p>
<p>Elles utilisent des technologies avancées.</p>
<p>Leur usage est strictement encadré par des règles.</p>
<p>Ces armes peuvent être très dangereuses.</p>
<p>Il est important d’apprendre la paix et la sécurité.</p>
""".strip(),
        "exercises": [
            qcm("Les armes modernes sont souvent...", ["moins puissantes", "plus puissantes", "en bois"], "plus puissantes"),
            short("Les armes modernes utilisent la...", "technologie"),
            short("Leur usage doit être...", "encadré"),
            qcm("Les armes modernes peuvent être...", ["sans danger", "dangereuses", "jouets"], "dangereuses"),
            short("Question de compréhension : quelle valeur faut-il apprendre ?", "la paix"),
            short("Activité d'application : écris une règle de sécurité.", "ne pas toucher"),
            short("Activité de dessin : dessine un symbole de paix.", "dessin réalisé"),
            qcm("Il faut privilégier...", ["la violence", "la paix", "la peur"], "la paix"),
            short("Question ouverte : pourquoi éviter la violence ?", "protéger les personnes"),
            short("Complète : Les armes modernes sont très ______.", "dangereuses"),
        ],
    },
]


class Command(BaseCommand):
    help = "Crée ou remplace CE1 > Histoire avec 11 leçons et 10 exercices par leçon."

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

        subjects_qs = Subject.objects.filter(level__in=ce1_levels).filter(Q(name__iexact="Histoire"))
        lessons_qs = Lesson.objects.filter(subject__in=subjects_qs)
        Exercise.objects.filter(lesson__in=lessons_qs).delete()
        lessons_qs.delete()
        subjects_qs.delete()

        subject = Subject.objects.create(level=level, name="Histoire")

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
                        curriculum_tag=f"{CURRICULUM_PREFIX}_{lesson_data['theme']}_Q{idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        self.stdout.write(self.style.SUCCESS("CE1 > Histoire mis à jour"))
        self.stdout.write(f"Leçons créées: {lessons_created}")
        self.stdout.write(f"Exercices créés: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
