from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CE1_SCIENCES_OBSERVATION"


def short(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


LESSONS = [
    {
        "theme": "VENT",
        "title": "Le vent",
        "content": """
<h2 style="color:#0f766e">Le vent</h2>
<p>Le vent est de l’air en mouvement.</p>
<p>On ne le voit pas directement, mais on voit ses effets.</p>
<p>Il peut être faible ou fort selon la météo.</p>
<p>Le vent fait bouger les arbres, les drapeaux et la poussière.</p>
<p>Le vent peut être utile, mais parfois dangereux quand il est très fort.</p>
""".strip(),
        "exercises": [
            short("Qu’est-ce que le vent ?", "de l’air en mouvement"),
            short("Peut-on voir le vent directement ?", "non"),
            short("Le vent peut être faible ou...", "fort"),
            short("Donne un effet du vent.", "les arbres bougent"),
            short("Le vent peut-il être dangereux ?", "oui"),
            short("Le vent fait bouger le...", "drapeau"),
            short("Le vent est-il une matière solide ?", "non"),
            short("Complète : Le vent est de l’air en ______.", "mouvement"),
            short("Quel élément météo est lié au vent ?", "l’air"),
            short("Le vent est-il toujours fort ?", "non"),
        ],
    },
    {
        "theme": "PLUIE",
        "title": "La pluie",
        "content": """
<h2 style="color:#0f766e">La pluie</h2>
<p>La pluie est de l’eau qui tombe des nuages.</p>
<p>Elle est importante pour les plantes, les animaux et les humains.</p>
<p>La pluie remplit les rivières et aide les cultures.</p>
<p>Trop de pluie peut causer des inondations.</p>
<p>Sans pluie, il peut y avoir la sécheresse.</p>
""".strip(),
        "exercises": [
            short("La pluie vient d’où ?", "des nuages"),
            short("La pluie est de quoi ?", "de l’eau"),
            short("La pluie aide surtout les...", "plantes"),
            short("Trop de pluie peut causer des...", "inondations"),
            short("Sans pluie, on parle de...", "sécheresse"),
            short("La pluie remplit les...", "rivières"),
            short("La pluie est-elle utile à l’agriculture ?", "oui"),
            short("Complète : La pluie tombe des ______.", "nuages"),
            short("La pluie est-elle importante pour la vie ?", "oui"),
            short("Quand il ne pleut pas longtemps, le sol devient...", "sec"),
        ],
    },
    {
        "theme": "THERMOMETRE",
        "title": "Le thermomètre",
        "content": """
<h2 style="color:#0f766e">Le thermomètre</h2>
<p>Le thermomètre est un instrument qui mesure la température.</p>
<p>On l’utilise pour savoir s’il fait chaud ou froid.</p>
<p>Il peut servir pour le corps humain et l’air.</p>
<p>La température se lit en degrés.</p>
<p>Un thermomètre aide à surveiller la santé.</p>
""".strip(),
        "exercises": [
            short("Le thermomètre mesure quoi ?", "la température"),
            short("La température se lit en...", "degrés"),
            short("Le thermomètre indique chaud ou...", "froid"),
            short("Peut-on l’utiliser pour le corps ?", "oui"),
            short("Un thermomètre est un...", "instrument"),
            short("Il aide à surveiller la...", "santé"),
            short("Complète : Le thermomètre mesure la ______.", "température"),
            short("Un thermomètre sert-il en météo ?", "oui"),
            short("Le thermomètre montre une valeur en...", "degrés"),
            short("Thermomètre médical : utile quand on est...", "malade"),
        ],
    },
    {
        "theme": "CORPS_HUMAIN",
        "title": "Les différentes parties du corps humain",
        "content": """
<h2 style="color:#0f766e">Les différentes parties du corps humain</h2>
<p>Le corps humain comprend la tête, le tronc et les membres.</p>
<p>Chaque partie a un rôle important dans la vie quotidienne.</p>
<p>Les bras et les mains servent à agir et à tenir des objets.</p>
<p>Les jambes et les pieds servent à marcher et courir.</p>
<p>Connaître son corps aide à mieux le protéger.</p>
""".strip(),
        "exercises": [
            short("Le corps a trois grandes parties : tête, tronc et...", "membres"),
            short("Les jambes servent à...", "marcher"),
            short("Les mains servent à...", "tenir"),
            short("La tête fait partie du...", "corps humain"),
            short("Les pieds servent à...", "se déplacer"),
            short("Le corps doit être...", "protégé"),
            short("Complète : bras et mains servent à ______.", "agir"),
            short("Les membres comprennent bras et...", "jambes"),
            short("Connaître son corps est-il important ?", "oui"),
            short("Le tronc est une partie du...", "corps"),
        ],
    },
    {
        "theme": "YEUX",
        "title": "Les yeux",
        "content": """
<h2 style="color:#0f766e">Les yeux</h2>
<p>Les yeux sont des organes de la vue.</p>
<p>Ils permettent de voir les objets, les couleurs et les mouvements.</p>
<p>Il faut protéger les yeux de la poussière et de la lumière forte.</p>
<p>On doit éviter de se frotter les yeux avec les mains sales.</p>
<p>Une bonne hygiène aide à garder les yeux en bonne santé.</p>
""".strip(),
        "exercises": [
            short("Les yeux servent à...", "voir"),
            short("Les yeux voient les...", "couleurs"),
            short("Il faut protéger les yeux de la...", "poussière"),
            short("Peut-on se frotter les yeux avec mains sales ?", "non"),
            short("Les yeux sont des organes de la...", "vue"),
            short("La lumière très forte peut-elle gêner les yeux ?", "oui"),
            short("Complète : Les yeux permettent de ______.", "voir"),
            short("L’hygiène des yeux est...", "importante"),
            short("Les yeux sont-ils fragiles ?", "oui"),
            short("Pour garder des yeux sains, il faut être...", "propre"),
        ],
    },
    {
        "theme": "SOYONS_PROPRES",
        "title": "Soyons propres",
        "content": """
<h2 style="color:#0f766e">Soyons propres</h2>
<p>Être propre protège la santé.</p>
<p>Il faut se laver les mains, le corps et les vêtements régulièrement.</p>
<p>Les ongles doivent être courts et propres.</p>
<p>Une maison propre limite les maladies.</p>
<p>La propreté est une bonne habitude de tous les jours.</p>
""".strip(),
        "exercises": [
            short("Être propre protège la...", "santé"),
            short("Il faut laver les...", "mains"),
            short("Les ongles doivent être...", "propres"),
            short("Une maison propre limite les...", "maladies"),
            short("La propreté est une...", "habitude"),
            short("Doit-on laver ses vêtements ?", "oui"),
            short("Complète : Soyons ______.", "propres"),
            short("La propreté est-elle utile chaque jour ?", "oui"),
            short("Se laver le corps est important ?", "oui"),
            short("La saleté peut apporter des...", "microbes"),
        ],
    },
    {
        "theme": "CHEVAL",
        "title": "Le cheval",
        "content": """
<h2 style="color:#0f766e">Le cheval</h2>
<p>Le cheval est un grand animal domestique.</p>
<p>Il se déplace vite et peut porter des charges.</p>
<p>Le cheval mange surtout de l’herbe et du foin.</p>
<p>Il vit souvent dans une écurie.</p>
<p>Le cheval aide l’homme dans certains travaux et déplacements.</p>
""".strip(),
        "exercises": [
            short("Le cheval est un animal...", "domestique"),
            short("Le cheval mange de l’...", "herbe"),
            short("Le cheval vit dans une...", "écurie"),
            short("Le cheval peut porter des...", "charges"),
            short("Le cheval se déplace...", "vite"),
            short("Le cheval aide l’...", "homme"),
            short("Complète : Le cheval est un grand ______.", "animal"),
            short("Le foin est une nourriture du...", "cheval"),
            short("Le cheval est utile pour les...", "déplacements"),
            short("Le cheval est-il un animal sauvage ici ?", "non"),
        ],
    },
    {
        "theme": "CHIEN",
        "title": "Le chien",
        "content": """
<h2 style="color:#0f766e">Le chien</h2>
<p>Le chien est un animal domestique fidèle.</p>
<p>Il garde la maison et accompagne l’homme.</p>
<p>Le chien mange des aliments adaptés et boit de l’eau propre.</p>
<p>Il faut le garder dans de bonnes conditions d’hygiène.</p>
<p>Un chien en bonne santé doit être bien nourri et soigné.</p>
""".strip(),
        "exercises": [
            short("Le chien est un animal...", "domestique"),
            short("Le chien garde la...", "maison"),
            short("Le chien doit boire de l’eau...", "propre"),
            short("Le chien est souvent...", "fidèle"),
            short("Il faut bien... le chien.", "soigner"),
            short("Le chien accompagne l’...", "homme"),
            short("Complète : Le chien garde la ______.", "maison"),
            short("Un chien mal nourri peut être...", "malade"),
            short("Le chien a besoin d’hygiène ?", "oui"),
            short("Le chien peut-il aider à la sécurité ?", "oui"),
        ],
    },
    {
        "theme": "POULE_OEUF",
        "title": "La poule et l'œuf",
        "content": """
<h2 style="color:#0f766e">La poule et l'œuf</h2>
<p>La poule pond des œufs.</p>
<p>Avec le temps et la chaleur, l’œuf peut donner un poussin.</p>
<p>La poule protège ses petits.</p>
<p>L’œuf est aussi un aliment pour l’homme.</p>
<p>La poule vit dans un poulailler.</p>
""".strip(),
        "exercises": [
            short("La poule pond des...", "œufs"),
            short("L’œuf peut donner un...", "poussin"),
            short("La poule protège ses...", "petits"),
            short("La poule vit dans un...", "poulailler"),
            short("L’œuf est aussi un...", "aliment"),
            short("Le poussin vient de l’...", "œuf"),
            short("Complète : La poule pond des ______.", "œufs"),
            short("La poule est-elle domestique ?", "oui"),
            short("Les œufs peuvent être mangés ?", "oui"),
            short("La chaleur aide l’œuf à...", "éclore"),
        ],
    },
    {
        "theme": "CARPE",
        "title": "La carpe",
        "content": """
<h2 style="color:#0f766e">La carpe</h2>
<p>La carpe est un poisson d’eau douce.</p>
<p>Elle vit dans les rivières, lacs ou étangs.</p>
<p>La carpe respire grâce à ses branchies.</p>
<p>Elle nage avec ses nageoires.</p>
<p>Comme les autres poissons, elle vit dans l’eau.</p>
""".strip(),
        "exercises": [
            short("La carpe est un...", "poisson"),
            short("La carpe vit dans l’eau...", "douce"),
            short("La carpe respire avec ses...", "branchies"),
            short("La carpe nage avec ses...", "nageoires"),
            short("La carpe vit dans un...", "étang"),
            short("La carpe peut vivre hors de l’eau ?", "non"),
            short("Complète : La carpe est un poisson d’eau ______.", "douce"),
            short("La carpe vit aussi dans les...", "rivières"),
            short("La carpe est-elle un mammifère ?", "non"),
            short("La carpe appartient aux...", "poissons"),
        ],
    },
    {
        "theme": "GRENOUILLE",
        "title": "La grenouille",
        "content": """
<h2 style="color:#0f766e">La grenouille</h2>
<p>La grenouille est un amphibien.</p>
<p>Elle vit près de l’eau et aussi sur la terre.</p>
<p>La grenouille se déplace en sautant.</p>
<p>Elle mange des insectes.</p>
<p>Son cycle de vie passe par le têtard avant l’adulte.</p>
""".strip(),
        "exercises": [
            short("La grenouille est un...", "amphibien"),
            short("La grenouille vit dans l’eau et sur la...", "terre"),
            short("La grenouille se déplace en...", "sautant"),
            short("La grenouille mange des...", "insectes"),
            short("Avant adulte, la grenouille est un...", "têtard"),
            short("La grenouille aime les lieux...", "humides"),
            short("Complète : La grenouille est un ______.", "amphibien"),
            short("La grenouille pond des...", "œufs"),
            short("Le têtard vit d’abord dans l’...", "eau"),
            short("La grenouille est-elle un oiseau ?", "non"),
        ],
    },
    {
        "theme": "HYGIENE_EAU",
        "title": "L'hygiène de l'eau",
        "content": """
<h2 style="color:#0f766e">L'hygiène de l'eau</h2>
<p>L’eau doit être propre pour être bue.</p>
<p>Une eau sale peut transmettre des maladies.</p>
<p>Il faut protéger les sources d’eau et les récipients.</p>
<p>On peut traiter l’eau avant de la boire.</p>
<p>L’hygiène de l’eau protège toute la famille.</p>
""".strip(),
        "exercises": [
            short("L’eau à boire doit être...", "propre"),
            short("L’eau sale peut causer des...", "maladies"),
            short("Il faut protéger les... d’eau.", "sources"),
            short("Doit-on couvrir les récipients d’eau ?", "oui"),
            short("L’hygiène de l’eau protège la...", "famille"),
            short("Peut-on traiter l’eau avant de boire ?", "oui"),
            short("Complète : Eau sale = risque de ______.", "maladie"),
            short("L’eau propre est importante pour la...", "santé"),
            short("On peut faire bouillir l’eau ?", "oui"),
            short("L’eau propre est-elle vitale ?", "oui"),
        ],
    },
    {
        "theme": "SUCRE",
        "title": "Le sucre",
        "content": """
<h2 style="color:#0f766e">Le sucre</h2>
<p>Le sucre donne de l’énergie au corps.</p>
<p>On le trouve dans plusieurs aliments et boissons.</p>
<p>Il ne faut pas consommer trop de sucre.</p>
<p>Trop de sucre peut abîmer les dents.</p>
<p>Une alimentation équilibrée limite les excès de sucre.</p>
""".strip(),
        "exercises": [
            short("Le sucre donne de l’...", "énergie"),
            short("Trop de sucre abîme les...", "dents"),
            short("Faut-il manger trop de sucre ?", "non"),
            short("Le sucre se trouve dans des...", "aliments"),
            short("L’excès de sucre est-il bon ?", "non"),
            short("Le sucre peut être dans les...", "boissons"),
            short("Complète : Le sucre donne de l’______.", "énergie"),
            short("Il faut une alimentation...", "équilibrée"),
            short("Le sucre est-il une source d’énergie ?", "oui"),
            short("La santé des dents dépend de l’...", "hygiène"),
        ],
    },
    {
        "theme": "HYGIENE_ALIMENTAIRE",
        "title": "Hygiène alimentaire",
        "content": """
<h2 style="color:#0f766e">Hygiène alimentaire</h2>
<p>L’hygiène alimentaire consiste à manger des aliments propres et sains.</p>
<p>Il faut laver les fruits et les mains avant de manger.</p>
<p>Les aliments doivent être bien conservés.</p>
<p>Il faut éviter les aliments avariés.</p>
<p>Bien manger aide à rester en bonne santé.</p>
""".strip(),
        "exercises": [
            short("Hygiène alimentaire = aliments...", "propres"),
            short("Avant de manger, il faut laver les...", "mains"),
            short("Il faut laver les...", "fruits"),
            short("Les aliments doivent être bien...", "conservés"),
            short("Faut-il manger des aliments avariés ?", "non"),
            short("Bien manger protège la...", "santé"),
            short("Complète : L’hygiène alimentaire évite les ______.", "maladies"),
            short("Il faut vérifier la propreté des...", "aliments"),
            short("Les mains sales peuvent apporter des...", "microbes"),
            short("L’hygiène alimentaire est-elle importante ?", "oui"),
        ],
    },
    {
        "theme": "SABLE",
        "title": "Le sable",
        "content": """
<h2 style="color:#0f766e">Le sable</h2>
<p>Le sable est formé de petits grains de roche.</p>
<p>On le trouve dans les rivières, les sols et les déserts.</p>
<p>Le sable est utilisé dans la construction.</p>
<p>Il sert aussi à fabriquer certains objets.</p>
<p>Le sable est une ressource utile, mais à utiliser avec soin.</p>
""".strip(),
        "exercises": [
            short("Le sable est formé de petits grains de...", "roche"),
            short("On trouve le sable dans les...", "rivières"),
            short("Le sable sert dans la...", "construction"),
            short("Le sable est-il utile ?", "oui"),
            short("Le sable peut venir des...", "sols"),
            short("Le sable est une...", "ressource"),
            short("Complète : Le sable est formé de petits ______.", "grains"),
            short("Le désert contient beaucoup de...", "sable"),
            short("Le sable sert à fabriquer des...", "objets"),
            short("Faut-il utiliser le sable avec soin ?", "oui"),
        ],
    },
    {
        "theme": "PETROLE_ESSENCE",
        "title": "Le pétrole et l'essence",
        "content": """
<h2 style="color:#0f766e">Le pétrole et l'essence</h2>
<p>Le pétrole est une ressource naturelle du sous-sol.</p>
<p>On transforme le pétrole pour obtenir des produits comme l’essence.</p>
<p>L’essence sert de carburant pour les véhicules.</p>
<p>Le pétrole est utile mais peut polluer s’il est mal utilisé.</p>
<p>Il faut protéger l’environnement lors de son exploitation.</p>
""".strip(),
        "exercises": [
            short("Le pétrole vient du...", "sous-sol"),
            short("L’essence vient du...", "pétrole"),
            short("L’essence sert de...", "carburant"),
            short("Le pétrole peut-il polluer ?", "oui"),
            short("Les véhicules utilisent de l’...", "essence"),
            short("Le pétrole est une ressource...", "naturelle"),
            short("Complète : Essence = produit du ______.", "pétrole"),
            short("Faut-il protéger l’environnement ?", "oui"),
            short("Le pétrole est-il fabriqué en usine ?", "non"),
            short("Le pétrole est important pour les...", "transports"),
        ],
    },
    {
        "theme": "TISSUS",
        "title": "Les tissus",
        "content": """
<h2 style="color:#0f766e">Les tissus</h2>
<p>Les tissus servent à fabriquer des vêtements et d’autres objets.</p>
<p>Ils peuvent être en coton, laine, soie ou matière synthétique.</p>
<p>Chaque tissu a des qualités différentes.</p>
<p>Il faut choisir un tissu adapté selon l’usage.</p>
<p>L’entretien des tissus permet de garder les vêtements propres et durables.</p>
""".strip(),
        "exercises": [
            short("Les tissus servent à fabriquer des...", "vêtements"),
            short("Un exemple de tissu naturel :", "coton"),
            short("Chaque tissu a des...", "qualités"),
            short("Il faut choisir le tissu selon l’...", "usage"),
            short("La laine est un type de...", "tissu"),
            short("Les tissus doivent être bien...", "entretenus"),
            short("Complète : Les tissus servent à faire des ______.", "vêtements"),
            short("Le coton est-il un tissu ?", "oui"),
            short("Un tissu peut être synthétique ?", "oui"),
            short("Entretenir les tissus les rend plus...", "durables"),
        ],
    },
]


class Command(BaseCommand):
    help = "Crée ou remplace CE1 > Sciences d'observation avec 17 leçons et 10 exercices par leçon."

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
            Q(name__iexact="Sciences d'observation")
            | Q(name__iexact="Sciences d’observation")
            | Q(name__iexact="Sciences d observation")
        )
        lessons_qs = Lesson.objects.filter(subject__in=subjects_qs)
        Exercise.objects.filter(lesson__in=lessons_qs).delete()
        lessons_qs.delete()
        subjects_qs.delete()

        subject = Subject.objects.create(level=level, name="Sciences d'observation")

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

        self.stdout.write(self.style.SUCCESS("CE1 > Sciences d'observation mis à jour"))
        self.stdout.write(f"Leçons créées: {lessons_created}")
        self.stdout.write(f"Exercices créés: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
