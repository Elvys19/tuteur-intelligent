from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CM2_HISTOIRE"


def short(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


LESSONS = [
    {
        "theme": "PERIODE_HISTORIQUE",
        "title": "Début de la période historique",
        "content": """
<h2 style="color:#0f766e">Début de la période historique</h2>
<p>La période historique commence lorsque les hommes ont inventé l’écriture.</p>
<p>Avant cela on parle de préhistoire.</p>
<p>L’écriture a permis de garder des traces du passé.</p>
<p>Les historiens utilisent les documents écrits pour comprendre l’histoire.</p>
<p>Grâce à ces traces, on peut connaître les événements anciens.</p>
""".strip(),
        "exercises": [
            short("L’histoire commence avec quoi ?", "l’écriture"),
            short("Avant l’histoire c’est quoi ?", "préhistoire"),
            short("Qui étudie l’histoire ?", "historien"),
            short("L’écriture sert à", "garder traces"),
            short("Vrai/Faux histoire commence avec feu", "faux"),
            short("L’histoire étudie", "passé"),
            short("Sans écriture on parle de", "préhistoire"),
            short("Complète : écriture aide à comprendre le ______", "passé"),
            short("Les documents servent à", "étudier"),
            short("Histoire = étude de quoi ?", "passé"),
        ],
    },
    {
        "theme": "ROYAUMES_MOSSI",
        "title": "Mise en place des royaumes mossi",
        "content": """
<h2 style="color:#0f766e">Mise en place des royaumes mossi</h2>
<p>Les royaumes mossi ont été fondés par des chefs puissants appelés Naaba.</p>
<p>Ils ont organisé le territoire et instauré des règles.</p>
<p>Les Mossi ont développé une société bien structurée avec des chefs, des guerriers et des cultivateurs.</p>
<p>Le pouvoir était organisé pour garder l’ordre dans le royaume.</p>
<p>Leur organisation politique a duré plusieurs siècles.</p>
""".strip(),
        "exercises": [
            short("Chef mossi", "Naaba"),
            short("Les royaumes mossi sont", "organisés"),
            short("Qui dirige ?", "roi"),
            short("Ils ont duré", "siècles"),
            short("Vrai/Faux Mossi n’avaient pas chef", "faux"),
            short("Société mossi était", "organisée"),
            short("Les Mossi étaient", "peuple"),
            short("Complète : roi mossi = ______", "Naaba"),
            short("Les royaumes avaient des", "règles"),
            short("Les Mossi vivaient en", "royaume"),
        ],
    },
    {
        "theme": "ORIGINE_OUEST",
        "title": "Origine des peuples de l’Ouest du Burkina",
        "content": """
<h2 style="color:#0f766e">Origine des peuples de l’Ouest du Burkina</h2>
<p>Les peuples de l’Ouest du Burkina Faso viennent de migrations anciennes.</p>
<p>Ils se sont installés dans différentes régions.</p>
<p>Chaque peuple a sa langue et ses traditions.</p>
<p>Ces migrations ont formé la diversité culturelle actuelle.</p>
<p>Cette diversité est une richesse nationale.</p>
""".strip(),
        "exercises": [
            short("Les peuples viennent de", "migrations"),
            short("Ils ont quoi chacun ?", "langue"),
            short("Diversité est", "richesse"),
            short("Ils se sont installés où ?", "régions"),
            short("Vrai/Faux tous parlent même langue", "faux"),
            short("Migration veut dire", "déplacement"),
            short("Les peuples ont des", "traditions"),
            short("Complète diversité culturelle = ______", "richesse"),
            short("Chaque peuple a son", "identité"),
            short("L’Ouest abrite", "plusieurs peuples"),
        ],
    },
    {
        "theme": "DJERMA",
        "title": "Invasion Djerma",
        "content": """
<h2 style="color:#0f766e">Invasion Djerma</h2>
<p>Les Djerma sont un peuple d’Afrique de l’Ouest.</p>
<p>Ils ont mené des attaques contre certains royaumes.</p>
<p>Ces invasions ont provoqué des conflits.</p>
<p>Les populations ont dû se défendre.</p>
<p>Ces événements font partie de l’histoire des luttes anciennes.</p>
""".strip(),
        "exercises": [
            short("Les Djerma sont", "peuple"),
            short("Ils ont fait quoi ?", "invasions"),
            short("Les invasions causent", "conflits"),
            short("Les populations ont fait", "défendre"),
            short("Vrai/Faux invasion = paix", "faux"),
            short("Les Djerma venaient d’", "Afrique Ouest"),
            short("Les invasions font partie de", "histoire"),
            short("Complète invasion cause ______", "conflit"),
            short("Les peuples ont résisté ?", "oui"),
            short("Une invasion est", "attaque"),
        ],
    },
    {
        "theme": "KONG_KENEDOUGOU",
        "title": "Incursion de Kong et razzia du Kénédougou",
        "content": """
<h2 style="color:#0f766e">Incursion de Kong et razzia du Kénédougou</h2>
<p>Le royaume de Kong menait parfois des expéditions appelées razzias.</p>
<p>Ces expéditions visaient à capturer des richesses ou des personnes.</p>
<p>Le royaume du Kénédougou a été attaqué lors de ces razzias.</p>
<p>Ces conflits ont marqué l’histoire régionale.</p>
<p>Ils ont laissé des traces dans la mémoire des peuples.</p>
""".strip(),
        "exercises": [
            short("Kong est", "royaume"),
            short("Razzia =", "attaque"),
            short("On capturait quoi ?", "richesses"),
            short("Royaume attaqué", "Kénédougou"),
            short("Vrai/Faux razzia = fête", "faux"),
            short("Les razzias étaient", "expéditions"),
            short("Elles faisaient", "guerre"),
            short("Complète razzia sert à prendre ______", "richesses"),
            short("Les conflits marquent", "histoire"),
            short("Kong était", "puissant"),
        ],
    },
    {
        "theme": "TRAITE_NOIRS",
        "title": "La traite des noirs",
        "content": """
<h2 style="color:#0f766e">La traite des noirs</h2>
<p>La traite des noirs était un commerce d’esclaves.</p>
<p>Des millions d’Africains ont été capturés et vendus.</p>
<p>Ils étaient envoyés vers d’autres continents.</p>
<p>Ce commerce a causé beaucoup de souffrances.</p>
<p>Aujourd’hui on enseigne cette histoire pour ne pas oublier.</p>
""".strip(),
        "exercises": [
            short("La traite est", "commerce esclaves"),
            short("Qui étaient capturés ?", "Africains"),
            short("Ils étaient envoyés", "autres continents"),
            short("La traite a causé", "souffrance"),
            short("Vrai/Faux traite était juste", "faux"),
            short("Les captifs étaient", "esclaves"),
            short("On apprend cela pour", "mémoire"),
            short("Complète traite = commerce d’______", "esclaves"),
            short("Elle a duré", "longtemps"),
            short("C’est une période", "triste"),
        ],
    },
    {
        "theme": "RESISTANCE_AFRICAINE",
        "title": "Résistance africaine : El Hadj Omar, Samory, Béhanzin, Rabah",
        "content": """
<h2 style="color:#0f766e">Résistance africaine : El Hadj Omar, Samory, Béhanzin, Rabah</h2>
<p>Plusieurs chefs africains ont résisté à la colonisation.</p>
<p>Parmi eux El Hadj Omar, Samory Touré, Béhanzin et Rabah.</p>
<p>Ils ont combattu pour défendre leurs terres.</p>
<p>Leur courage est un symbole de résistance.</p>
<p>Ils sont aujourd’hui des héros historiques.</p>
""".strip(),
        "exercises": [
            short("Ces hommes étaient", "résistants"),
            short("Ils combattaient qui ?", "colonisateurs"),
            short("Leur but", "défendre terre"),
            short("Ce sont des", "héros"),
            short("Vrai/Faux ils ont abandonné", "faux"),
            short("Samory était", "chef"),
            short("Ils sont connus pour", "courage"),
            short("Complète résistance = lutte pour ______", "liberté"),
            short("Ils ont marqué", "histoire"),
            short("Leur souvenir est", "important"),
        ],
    },
    {
        "theme": "PREMIERE_GUERRE_MONDIALE",
        "title": "Première guerre mondiale",
        "content": """
<h2 style="color:#0f766e">Première guerre mondiale</h2>
<p>La Première Guerre mondiale a eu lieu de 1914 à 1918.</p>
<p>Plusieurs pays d’Europe et d’ailleurs se sont combattus.</p>
<p>Les combats ont causé beaucoup de morts et de destructions.</p>
<p>Des Africains ont aussi participé comme soldats.</p>
<p>Cette guerre a changé le monde.</p>
""".strip(),
        "exercises": [
            short("La Première Guerre mondiale commence en", "1914"),
            short("Elle se termine en", "1918"),
            short("Elle a causé", "destructions"),
            short("Des Africains ont participé ?", "oui"),
            short("Vrai/Faux elle a duré 1 an", "faux"),
            short("C’était une guerre", "mondiale"),
            short("Conséquence principale", "beaucoup de morts"),
            short("Elle a changé", "le monde"),
            short("Période 1914-1918 = quelle guerre ?", "Première guerre mondiale"),
            short("Les soldats venaient de", "plusieurs pays"),
        ],
    },
    {
        "theme": "INSTITUTIONS_AFRICAINES",
        "title": "Institutions africaines",
        "content": """
<h2 style="color:#0f766e">Institutions africaines</h2>
<p>Les institutions africaines réunissent des pays pour coopérer.</p>
<p>Elles aident à résoudre des problèmes communs.</p>
<p>L’Union africaine est une institution importante.</p>
<p>Les pays y discutent de paix, d’éducation et de développement.</p>
<p>La coopération renforce le continent.</p>
""".strip(),
        "exercises": [
            short("Une institution africaine connue", "Union africaine"),
            short("Elles servent à", "coopérer"),
            short("Les pays y discutent de", "paix"),
            short("Vrai/Faux elles divisent les pays", "faux"),
            short("Elles aident le", "développement"),
            short("Les institutions regroupent des", "pays"),
            short("But principal", "résoudre problèmes"),
            short("Coopération renforce", "continent"),
            short("Domaine discuté", "éducation"),
            short("Union africaine est une", "institution"),
        ],
    },
    {
        "theme": "INSTITUTIONS_INTERNATIONALES",
        "title": "Institutions internationales",
        "content": """
<h2 style="color:#0f766e">Institutions internationales</h2>
<p>Les institutions internationales regroupent des pays du monde entier.</p>
<p>L’ONU est un exemple important.</p>
<p>Elles travaillent pour la paix, la santé et l’éducation.</p>
<p>Elles soutiennent les pays en difficulté.</p>
<p>Leur rôle est d’aider à construire un monde plus stable.</p>
""".strip(),
        "exercises": [
            short("Exemple d’institution internationale", "ONU"),
            short("Elles travaillent pour la", "paix"),
            short("Elles aident les pays en", "difficulté"),
            short("Vrai/Faux ONU est locale", "faux"),
            short("Domaine soutenu", "santé"),
            short("Elles regroupent des pays du", "monde"),
            short("Leur rôle est d’aider à", "stabilité"),
            short("Domaine soutenu aussi", "éducation"),
            short("Institutions internationales = coopération", "mondiale"),
            short("ONU est une organisation", "internationale"),
        ],
    },
    {
        "theme": "INVENTIONS",
        "title": "Les inventions",
        "content": """
<h2 style="color:#0f766e">Les inventions</h2>
<p>Les inventions ont transformé la vie des populations.</p>
<p>Elles ont apporté de nouveaux outils pour travailler et communiquer.</p>
<p>Certaines inventions facilitent les transports.</p>
<p>D’autres inventions améliorent la santé et l’école.</p>
<p>Les inventions marquent l’histoire moderne.</p>
""".strip(),
        "exercises": [
            short("Les inventions ont", "transformé la vie"),
            short("Elles servent à", "faciliter"),
            short("Elles améliorent aussi", "communication"),
            short("Vrai/Faux une invention ne sert jamais", "faux"),
            short("Elles peuvent aider les", "transports"),
            short("Elles peuvent aider la", "santé"),
            short("Elles marquent l’histoire", "moderne"),
            short("Invention = nouvelle", "création"),
            short("On invente pour", "résoudre des problèmes"),
            short("Les inventions aident la", "population"),
        ],
    },
    {
        "theme": "INDUSTRIE",
        "title": "L’industrie",
        "content": """
<h2 style="color:#0f766e">L’industrie</h2>
<p>L’industrie permet de fabriquer des objets en grande quantité.</p>
<p>Les usines utilisent des machines pour accélérer le travail.</p>
<p>La production devient plus rapide et plus régulière.</p>
<p>L’industrie a changé la vie économique de nombreux pays.</p>
<p>Elle fait partie des grands changements de l’histoire récente.</p>
""".strip(),
        "exercises": [
            short("L’industrie fabrique en", "grande quantité"),
            short("Lieu principal de production", "usine"),
            short("Les usines utilisent des", "machines"),
            short("Vrai/Faux l’industrie ralentit toujours", "faux"),
            short("La production devient plus", "rapide"),
            short("Elle a changé la vie", "économique"),
            short("L’industrie appartient à l’histoire", "récente"),
            short("Usine = lieu de", "fabrication"),
            short("Les machines servent à", "accélérer"),
            short("L’industrie produit des", "objets"),
        ],
    },
    {
        "theme": "PREHISTOIRE_BURKINA",
        "title": "La préhistoire au Burkina",
        "content": """
<h2 style="color:#0f766e">La préhistoire au Burkina</h2>
<p>La préhistoire correspond à la période avant l’écriture.</p>
<p>Au Burkina Faso, des traces anciennes montrent la présence humaine depuis longtemps.</p>
<p>Les outils en pierre et les vestiges aident les chercheurs.</p>
<p>Ces découvertes expliquent la vie des premiers habitants.</p>
<p>Elles sont importantes pour connaître nos origines.</p>
""".strip(),
        "exercises": [
            short("La préhistoire est avant", "écriture"),
            short("On trouve des traces au", "Burkina Faso"),
            short("Exemple de trace", "outils en pierre"),
            short("Qui étudie les vestiges ?", "chercheurs"),
            short("Vrai/Faux préhistoire est après écriture", "faux"),
            short("Elle montre la vie des", "premiers habitants"),
            short("Les découvertes expliquent nos", "origines"),
            short("Vestige = trace du", "passé"),
            short("Période préhistoire", "ancienne"),
            short("But de l’étude", "connaître l’histoire"),
        ],
    },
    {
        "theme": "ROYAUMES_MOSSE",
        "title": "Les royaumes mossé",
        "content": """
<h2 style="color:#0f766e">Les royaumes mossé</h2>
<p>Les royaumes mossé ont occupé une place importante dans l’histoire du Burkina Faso.</p>
<p>Ils étaient dirigés par des Naaba.</p>
<p>Leur organisation reposait sur des règles et une hiérarchie.</p>
<p>Ils ont résisté à plusieurs attaques extérieures.</p>
<p>Leur héritage reste visible aujourd’hui.</p>
""".strip(),
        "exercises": [
            short("Les royaumes mossé sont liés au", "Burkina Faso"),
            short("Le chef s’appelle", "Naaba"),
            short("Ils avaient une", "organisation"),
            short("Vrai/Faux ils n’avaient pas de règles", "faux"),
            short("Ils ont résisté à des", "attaques"),
            short("Leur héritage est encore", "visible"),
            short("Royaume mossé = pouvoir", "traditionnel"),
            short("Naaba est un", "chef"),
            short("Ils ont marqué", "histoire"),
            short("Leur société était", "hiérarchisée"),
        ],
    },
    {
        "theme": "NAABA_WOBGO",
        "title": "Résistance du Naaba Wobgo",
        "content": """
<h2 style="color:#0f766e">Résistance du Naaba Wobgo</h2>
<p>Le Naaba Wobgo est connu pour sa résistance face à la colonisation.</p>
<p>Il a défendu son territoire contre les envahisseurs.</p>
<p>Son action symbolise le courage et la dignité.</p>
<p>Son nom est souvent cité dans l’histoire du Burkina Faso.</p>
<p>Il représente la volonté de liberté.</p>
""".strip(),
        "exercises": [
            short("Naaba Wobgo est connu pour", "résistance"),
            short("Il défendait son", "territoire"),
            short("Vrai/Faux il a aidé les colonisateurs", "faux"),
            short("Son action symbolise", "courage"),
            short("Il est lié à l’histoire du", "Burkina Faso"),
            short("Valeur représentée", "liberté"),
            short("Il a combattu les", "envahisseurs"),
            short("Son souvenir reste", "important"),
            short("Naaba Wobgo était un", "chef"),
            short("Sa résistance montre la", "dignité"),
        ],
    },
    {
        "theme": "COLONISATION",
        "title": "La colonisation",
        "content": """
<h2 style="color:#0f766e">La colonisation</h2>
<p>La colonisation est la domination d’un pays par une puissance étrangère.</p>
<p>En Afrique, plusieurs territoires ont été colonisés.</p>
<p>Les populations ont subi des changements politiques et économiques.</p>
<p>Des résistances ont existé dans de nombreuses régions.</p>
<p>La colonisation a marqué durablement l’histoire.</p>
""".strip(),
        "exercises": [
            short("La colonisation est une", "domination"),
            short("Elle vient d’une puissance", "étrangère"),
            short("Vrai/Faux aucun peuple n’a résisté", "faux"),
            short("Elle a changé la vie", "politique et économique"),
            short("L’Afrique a été", "colonisée"),
            short("Des résistances ont", "existé"),
            short("La colonisation a marqué", "histoire"),
            short("Un territoire colonisé perd une partie de sa", "liberté"),
            short("Période coloniale = période", "difficile"),
            short("La colonisation concerne le", "passé"),
        ],
    },
    {
        "theme": "BURKINA_1919_AUJOURDHUI",
        "title": "Le Burkina Faso de 1919 à aujourd’hui",
        "content": """
<h2 style="color:#0f766e">Le Burkina Faso de 1919 à aujourd’hui</h2>
<p>L’histoire récente du Burkina Faso commence avec la création de la colonie de Haute-Volta en 1919.</p>
<p>Le pays a ensuite connu des changements politiques importants.</p>
<p>En 1960, il devient indépendant.</p>
<p>En 1984, le nom Burkina Faso est adopté.</p>
<p>Aujourd’hui, le pays continue de construire son avenir.</p>
""".strip(),
        "exercises": [
            short("Haute-Volta est créée en", "1919"),
            short("Indépendance en", "1960"),
            short("Nom Burkina Faso adopté en", "1984"),
            short("Vrai/Faux Burkina Faso est un ancien nom colonial", "faux"),
            short("Avant Burkina Faso, le pays s’appelait", "Haute-Volta"),
            short("Le pays connaît des", "changements politiques"),
            short("Aujourd’hui il construit son", "avenir"),
            short("1919-1960-1984 sont des dates", "importantes"),
            short("L’indépendance signifie", "liberté politique"),
            short("Le Burkina Faso est un pays", "africain"),
        ],
    },
]


class Command(BaseCommand):
    help = "Remplace le contenu CM2 > Histoire (leçons + exercices)."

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

        subject = Subject.objects.filter(level=level, name__iexact="Histoire").order_by("id").first()
        if subject is None:
            subject = Subject.objects.create(level=level, name="Histoire")

        lessons_qs = Lesson.objects.filter(subject=subject)
        Exercise.objects.filter(lesson__in=lessons_qs).delete()
        lessons_qs.delete()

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

        self._safe_write(self.style.SUCCESS("✔ Histoire CM2 mise à jour"))
        self._safe_write(f"✔ {lessons_created} leçons insérées")
        self._safe_write(f"✔ {exercises_created} exercices insérés")
