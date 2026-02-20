from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CE1_GEOGRAPHIE"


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
        "theme": "ORIENTATION_POINTS_CARDINAUX",
        "title": "La notion d'orientation : les quatre points cardinaux",
        "content": """
<h2 style="color:#0f766e">La notion d'orientation : les quatre points cardinaux</h2>
<p>Pour s’orienter, on utilise quatre directions principales : Nord, Sud, Est et Ouest.</p>
<p>Le Nord est en face quand on lit une carte classique.</p>
<p>Le Sud est à l’opposé du Nord.</p>
<p>L’Est est à droite et l’Ouest à gauche quand on regarde vers le Nord.</p>
<p>Les points cardinaux servent à se repérer dans la ville, dans un village et sur une carte.</p>
<p>Une boussole aide à trouver ces directions.</p>
<p>Les explorateurs utilisent aussi ces repères.</p>
<p>À l’école, on peut orienter le plan de la cour avec ces points.</p>
<p>Apprendre les points cardinaux rend la lecture de carte plus facile.</p>
<p><strong>À retenir :</strong> N, S, E, O sont les 4 repères d’orientation.</p>
<svg width="320" height="200" viewBox="0 0 320 200" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:6px;">
  <circle cx="160" cy="100" r="62" fill="none" stroke="#0f766e" stroke-width="4"/>
  <line x1="160" y1="30" x2="160" y2="170" stroke="#2563eb" stroke-width="4"/>
  <line x1="90" y1="100" x2="230" y2="100" stroke="#f97316" stroke-width="4"/>
  <text x="154" y="22" font-size="14">N</text>
  <text x="154" y="188" font-size="14">S</text>
  <text x="238" y="104" font-size="14">E</text>
  <text x="78" y="104" font-size="14">O</text>
</svg>
""".strip(),
        "exercises": [
            qcm("Quels sont les points cardinaux ?", ["Nord, Sud, Est, Ouest", "Haut, Bas, Milieu, Bord", "Matin, Soir, Nuit, Jour"], "Nord, Sud, Est, Ouest"),
            short("Question ouverte : à quoi servent les points cardinaux ?", "à s’orienter"),
            short("Activité de dessin : trace une boussole et place N, S, E, O.", "boussole correcte"),
            qcm("Le Sud est...", ["en face du Nord", "à droite du Nord", "au milieu"], "en face du Nord"),
            short("Question de compréhension : où est l’Est quand tu regardes le Nord ?", "à droite"),
            short("Activité d'application : indique le Nord sur le plan de ta classe.", "Nord indiqué"),
            qcm("Une boussole sert à...", ["mesurer la pluie", "s’orienter", "dessiner"], "s’orienter"),
            short("Question ouverte : cite une situation où tu utilises l’orientation.", "réponse pertinente"),
            short("Activité de dessin : dessine ta rue et ajoute N, S, E, O.", "dessin annoté"),
            short("Activité d'application : relie chaque direction à sa lettre (Nord-N, etc.).", "liaisons correctes"),
        ],
    },
    {
        "theme": "HORIZON",
        "title": "L'horizon",
        "content": """
<h2 style="color:#0f766e">L'horizon</h2>
<p>L’horizon est la ligne qui semble séparer le ciel et la terre.</p>
<p>Quand on regarde loin, on voit cette ligne au bout du paysage.</p>
<p>À la mer, l’horizon paraît droit.</p>
<p>En montagne, l’horizon est découpé par les reliefs.</p>
<p>L’horizon change selon l’endroit où l’on se trouve.</p>
<p>Il aide à observer le paysage autour de nous.</p>
<p>Le matin et le soir, les couleurs de l’horizon changent.</p>
<p>Observer l’horizon développe le sens de l’observation.</p>
<p>On peut dessiner l’horizon sur une feuille.</p>
<p><strong>À retenir :</strong> l’horizon est un repère visuel important.</p>
<svg width="320" height="200" viewBox="0 0 320 200" xmlns="http://www.w3.org/2000/svg" style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:12px;padding:6px;">
  <rect x="0" y="0" width="320" height="100" fill="#bfdbfe"/>
  <rect x="0" y="100" width="320" height="100" fill="#a7f3d0"/>
  <line x1="0" y1="100" x2="320" y2="100" stroke="#334155" stroke-width="2"/>
  <polygon points="90,100 125,65 160,100" fill="#94a3b8"/>
  <polygon points="165,100 205,58 245,100" fill="#64748b"/>
  <circle cx="275" cy="36" r="16" fill="#fde047"/>
</svg>
""".strip(),
        "exercises": [
            short("Question ouverte : décris l’horizon que tu vois.", "description correcte"),
            short("Activité de dessin : dessine l’horizon depuis ta maison.", "dessin réalisé"),
            qcm("L’horizon sépare...", ["la terre et le ciel", "la classe et la cour", "la pluie et le vent"], "la terre et le ciel"),
            short("Question de compréhension : pourquoi l’horizon change-t-il ?", "selon le lieu"),
            qcm("À la mer, l’horizon semble...", ["droit", "cassé", "invisible"], "droit"),
            short("Activité d'application : compare horizon de mer et de montagne.", "comparaison correcte"),
            short("Question ouverte : quels éléments vois-tu à l’horizon ?", "éléments pertinents"),
            short("Activité de dessin : colorie un horizon matin et soir.", "dessin colorié"),
            qcm("Observer l’horizon aide à...", ["mieux regarder", "écrire plus vite", "compter"], "mieux regarder"),
            short("Activité d'application : classe ces mots (horizon/sol/ciel).", "classement correct"),
        ],
    },
    {
        "theme": "NOTION_PLAN",
        "title": "Notion de plan",
        "content": """
<h2 style="color:#0f766e">Notion de plan</h2>
<p>Un plan est un dessin vu de dessus.</p>
<p>Il représente un lieu de manière simple.</p>
<p>Un plan montre où se trouvent les éléments importants.</p>
<p>On utilise des symboles pour représenter les objets.</p>
<p>Le plan aide à se repérer dans un espace.</p>
<p>On peut faire le plan d’une chambre, d’une école ou d’un village.</p>
<p>Le plan ne montre pas tous les détails, seulement l’essentiel.</p>
<p>Il faut placer correctement les objets sur le plan.</p>
<p>Lire un plan aide à trouver un chemin.</p>
<p><strong>À retenir :</strong> un plan est une représentation simplifiée d’un espace.</p>
<svg width="320" height="200" viewBox="0 0 320 200" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:6px;">
  <rect x="30" y="30" width="260" height="140" fill="none" stroke="#0f766e" stroke-width="3"/>
  <rect x="40" y="40" width="70" height="40" fill="#bfdbfe"/><text x="50" y="64" font-size="10">Salle</text>
  <rect x="120" y="40" width="70" height="40" fill="#fde68a"/><text x="130" y="64" font-size="10">Bureau</text>
  <rect x="200" y="40" width="80" height="40" fill="#fecaca"/><text x="210" y="64" font-size="10">Cour</text>
  <line x1="30" y1="100" x2="290" y2="100" stroke="#94a3b8" stroke-dasharray="5 4"/>
  <text x="36" y="115" font-size="10">Vue de dessus</text>
</svg>
""".strip(),
        "exercises": [
            qcm("Un plan est une vue...", ["de dessus", "de côté", "de face"], "de dessus"),
            short("Question ouverte : à quoi sert un plan ?", "à se repérer"),
            short("Activité de dessin : fais le plan de ta chambre.", "plan réalisé"),
            qcm("Un plan montre surtout...", ["l’essentiel", "tous les détails", "les couleurs"], "l’essentiel"),
            short("Question de compréhension : pourquoi utiliser des symboles ?", "pour simplifier"),
            short("Activité d'application : place la porte et la fenêtre sur un plan.", "éléments placés"),
            short("Question ouverte : cite un lieu qu’on peut représenter en plan.", "école"),
            short("Activité de dessin : trace un plan simple de ton salon.", "dessin correct"),
            qcm("Lire un plan aide à...", ["trouver un chemin", "chanter", "nager"], "trouver un chemin"),
            short("Activité d'application : relie symbole et objet (table, porte).", "liaisons correctes"),
        ],
    },
    {
        "theme": "PLAN_CLASSE",
        "title": "Le plan de la classe",
        "content": """
<h2 style="color:#0f766e">Le plan de la classe</h2>
<p>Le plan de la classe montre la position des tables et du tableau.</p>
<p>Il indique aussi la porte, les fenêtres et le bureau de l’enseignant.</p>
<p>Le plan aide les élèves à se repérer rapidement.</p>
<p>Il peut servir pour organiser les places.</p>
<p>Un plan clair évite les confusions.</p>
<p>On dessine les objets avec des formes simples.</p>
<p>Il faut respecter les positions réelles.</p>
<p>Le plan de classe est utile pour préparer des activités.</p>
<p>On peut comparer différents plans de classe.</p>
<p><strong>À retenir :</strong> le plan de classe est un outil d’organisation.</p>
<svg width="320" height="210" viewBox="0 0 320 210" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:6px;">
  <rect x="20" y="20" width="280" height="170" fill="none" stroke="#0f766e" stroke-width="3"/>
  <rect x="120" y="28" width="80" height="18" fill="#93c5fd"/><text x="138" y="41" font-size="10">Tableau</text>
  <rect x="45" y="65" width="40" height="25" fill="#fde68a"/><rect x="95" y="65" width="40" height="25" fill="#fde68a"/>
  <rect x="145" y="65" width="40" height="25" fill="#fde68a"/><rect x="195" y="65" width="40" height="25" fill="#fde68a"/>
  <rect x="45" y="105" width="40" height="25" fill="#fde68a"/><rect x="95" y="105" width="40" height="25" fill="#fde68a"/>
  <rect x="145" y="105" width="40" height="25" fill="#fde68a"/><rect x="195" y="105" width="40" height="25" fill="#fde68a"/>
  <rect x="240" y="150" width="45" height="24" fill="#fecaca"/><text x="246" y="166" font-size="9">Maître</text>
</svg>
""".strip(),
        "exercises": [
            short("Question ouverte : quels éléments trouve-t-on sur le plan de la classe ?", "tables tableau porte"),
            short("Activité de dessin : dessine ta classe vue de dessus.", "dessin réalisé"),
            qcm("Le tableau est souvent...", ["devant", "derrière", "dehors"], "devant"),
            short("Question de compréhension : pourquoi faire un plan de classe ?", "mieux s’organiser"),
            short("Activité d'application : place ton bureau sur le plan.", "bureau placé"),
            qcm("Le plan de classe sert à...", ["se repérer", "chanter", "compter l’âge"], "se repérer"),
            short("Question ouverte : où est la porte dans ta classe ?", "réponse correcte"),
            short("Activité de dessin : ajoute les fenêtres au plan.", "fenêtres ajoutées"),
            short("Question de compréhension : faut-il respecter les positions réelles ?", "oui"),
            short("Activité d'application : compare deux plans de classe.", "comparaison correcte"),
        ],
    },
    {
        "theme": "PLAN_ECOLE",
        "title": "Le plan de l'école",
        "content": """
<h2 style="color:#0f766e">Le plan de l'école</h2>
<p>Le plan de l’école représente les bâtiments et les espaces importants.</p>
<p>On y voit les classes, la cour, les toilettes et le bureau.</p>
<p>Ce plan aide à se déplacer facilement dans l’école.</p>
<p>Il permet aussi de trouver les sorties.</p>
<p>Un plan clair améliore la sécurité.</p>
<p>On peut l’utiliser pour expliquer un trajet.</p>
<p>Les symboles rendent le plan plus lisible.</p>
<p>Le plan de l’école est utile pour les nouveaux élèves.</p>
<p>Il montre les grands repères de l’établissement.</p>
<p><strong>À retenir :</strong> le plan d’école aide à s’orienter rapidement.</p>
<svg width="320" height="210" viewBox="0 0 320 210" xmlns="http://www.w3.org/2000/svg" style="background:#eef2ff;border:1px solid #c7d2fe;border-radius:12px;padding:6px;">
  <rect x="20" y="20" width="280" height="170" fill="none" stroke="#3730a3" stroke-width="3"/>
  <rect x="35" y="35" width="90" height="50" fill="#bfdbfe"/><text x="56" y="63" font-size="10">Classes</text>
  <rect x="135" y="35" width="70" height="50" fill="#fecaca"/><text x="145" y="63" font-size="10">Bureau</text>
  <rect x="215" y="35" width="70" height="50" fill="#fde68a"/><text x="222" y="63" font-size="10">Toilettes</text>
  <rect x="35" y="95" width="250" height="80" fill="#bbf7d0"/><text x="142" y="138" font-size="11">Cour</text>
  <line x1="20" y1="120" x2="8" y2="120" stroke="#0f172a" stroke-width="3"/>
  <text x="2" y="136" font-size="9">Sortie</text>
</svg>
""".strip(),
        "exercises": [
            short("Question ouverte : cite 3 espaces du plan d’école.", "classes cour bureau"),
            short("Activité de dessin : dessine le plan de ton école.", "dessin réalisé"),
            qcm("Le plan de l’école aide à...", ["s’orienter", "jouer de la musique", "mesurer la pluie"], "s’orienter"),
            short("Question de compréhension : pourquoi montrer les sorties ?", "sécurité"),
            short("Activité d'application : trace le trajet entrée → classe.", "trajet correct"),
            qcm("La cour est un espace de...", ["jeu", "cuisson", "sommeil"], "jeu"),
            short("Question ouverte : où se trouve le bureau du directeur ?", "réponse correcte"),
            short("Activité de dessin : colorie les différentes zones du plan.", "zones coloriées"),
            short("Question de compréhension : à qui sert le plan ?", "à tous"),
            short("Activité d'application : place les toilettes sur un plan vide.", "placement correct"),
        ],
    },
    {
        "theme": "PLAN_VILLAGE",
        "title": "Le plan du village",
        "content": """
<h2 style="color:#0f766e">Le plan du village</h2>
<p>Le plan du village montre les maisons, routes et lieux importants.</p>
<p>On y place l’école, le marché, le centre de santé et la mairie.</p>
<p>Ce plan aide à comprendre l’organisation du village.</p>
<p>Il facilite les déplacements des habitants.</p>
<p>On peut repérer les chemins principaux.</p>
<p>Le plan montre aussi les points d’eau.</p>
<p>Il sert à expliquer où se trouve un lieu précis.</p>
<p>Les symboles simplifient la lecture du plan.</p>
<p>Le plan du village est utile pour tous.</p>
<p><strong>À retenir :</strong> un plan de village aide à localiser les services.</p>
<svg width="320" height="210" viewBox="0 0 320 210" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:6px;">
  <rect x="20" y="20" width="280" height="170" fill="none" stroke="#0f766e" stroke-width="3"/>
  <rect x="35" y="35" width="60" height="35" fill="#bfdbfe"/><text x="42" y="56" font-size="9">Ecole</text>
  <rect x="110" y="35" width="60" height="35" fill="#fde68a"/><text x="116" y="56" font-size="9">Marché</text>
  <rect x="185" y="35" width="90" height="35" fill="#fecaca"/><text x="192" y="56" font-size="9">Santé</text>
  <line x1="30" y1="95" x2="290" y2="95" stroke="#64748b" stroke-width="5"/>
  <line x1="160" y1="80" x2="160" y2="180" stroke="#64748b" stroke-width="5"/>
  <circle cx="70" cy="150" r="16" fill="#bae6fd"/><text x="52" y="154" font-size="9">Eau</text>
  <rect x="220" y="130" width="55" height="35" fill="#bbf7d0"/><text x="230" y="151" font-size="9">Mairie</text>
</svg>
""".strip(),
        "exercises": [
            short("Question ouverte : quels lieux importants trouve-t-on dans un village ?", "école marché santé"),
            short("Activité de dessin : dessine le plan de ton village.", "dessin réalisé"),
            qcm("Le plan du village sert à...", ["se repérer", "faire du sport", "jouer de la flûte"], "se repérer"),
            short("Question de compréhension : pourquoi placer les routes sur le plan ?", "faciliter déplacements"),
            short("Activité d'application : indique le chemin maison → école.", "chemin correct"),
            qcm("Le marché est un lieu pour...", ["acheter et vendre", "dormir", "nager"], "acheter et vendre"),
            short("Question ouverte : où placerais-tu le centre de santé ?", "réponse pertinente"),
            short("Activité de dessin : ajoute un point d’eau au plan.", "point d’eau ajouté"),
            short("Question de compréhension : que montre un symbole sur un plan ?", "un lieu"),
            short("Activité d'application : relie lieu et fonction (école/apprendre).", "liaisons correctes"),
        ],
    },
    {
        "theme": "CIEL",
        "title": "Le ciel",
        "content": """
<h2 style="color:#0f766e">Le ciel</h2>
<p>Le ciel est l’espace que l’on voit au-dessus de nous.</p>
<p>Le jour, il est éclairé par le Soleil.</p>
<p>La nuit, on voit la Lune et les étoiles.</p>
<p>Le ciel change selon le temps : clair, nuageux ou sombre.</p>
<p>Les couleurs du ciel changent du matin au soir.</p>
<p>Le ciel nous donne des indices sur la météo.</p>
<p>Observer le ciel aide à prévoir le temps qu’il fera.</p>
<p>On peut dessiner le ciel à différents moments.</p>
<p>Le ciel fait partie de notre environnement.</p>
<p><strong>À retenir :</strong> le ciel change au cours de la journée.</p>
<svg width="320" height="210" viewBox="0 0 320 210" xmlns="http://www.w3.org/2000/svg" style="background:#dbeafe;border:1px solid #93c5fd;border-radius:12px;padding:6px;">
  <circle cx="48" cy="44" r="16" fill="#fde047"/>
  <ellipse cx="120" cy="70" rx="40" ry="18" fill="#ffffff"/>
  <ellipse cx="220" cy="58" rx="34" ry="14" fill="#ffffff"/>
  <rect x="0" y="150" width="320" height="60" fill="#bbf7d0"/>
  <text x="126" y="32" font-size="12">Le ciel</text>
</svg>
""".strip(),
        "exercises": [
            qcm("Le jour, le ciel est éclairé par...", ["la Lune", "le Soleil", "les lampes"], "le Soleil"),
            short("Question ouverte : que vois-tu dans le ciel la nuit ?", "lune et étoiles"),
            short("Activité de dessin : dessine le ciel le matin.", "dessin réalisé"),
            qcm("Le ciel peut être...", ["clair ou nuageux", "toujours noir", "toujours rouge"], "clair ou nuageux"),
            short("Question de compréhension : pourquoi observer le ciel ?", "connaître la météo"),
            short("Activité d'application : compare ciel du matin et du soir.", "comparaison correcte"),
            short("Question ouverte : quelle couleur a le ciel en général ?", "bleu"),
            short("Activité de dessin : dessine le ciel la nuit.", "dessin réalisé"),
            qcm("La Lune apparaît surtout...", ["la nuit", "à midi", "jamais"], "la nuit"),
            short("Activité d'application : note le ciel observé pendant 3 jours.", "notes correctes"),
        ],
    },
    {
        "theme": "RELIEF",
        "title": "Le relief",
        "content": """
<h2 style="color:#0f766e">Le relief</h2>
<p>Le relief est la forme de la surface de la Terre.</p>
<p>Il existe des plaines, des collines et des montagnes.</p>
<p>Certains reliefs sont plats, d’autres sont élevés.</p>
<p>Le relief influence les paysages et les activités humaines.</p>
<p>En plaine, il est plus facile de construire des routes.</p>
<p>En montagne, les pentes sont plus fortes.</p>
<p>Le relief peut aussi influencer le climat local.</p>
<p>Observer le relief aide à mieux comprendre un lieu.</p>
<p>On peut représenter le relief sur une carte simple.</p>
<p><strong>À retenir :</strong> le relief décrit les formes du terrain.</p>
<svg width="320" height="210" viewBox="0 0 320 210" xmlns="http://www.w3.org/2000/svg" style="background:#ecfeff;border:1px solid #bae6fd;border-radius:12px;padding:6px;">
  <rect x="0" y="140" width="320" height="70" fill="#bbf7d0"/>
  <polygon points="20,140 80,70 140,140" fill="#94a3b8"/>
  <polygon points="120,140 190,52 260,140" fill="#64748b"/>
  <rect x="20" y="150" width="80" height="24" fill="#86efac"/>
  <text x="30" y="167" font-size="10">Plaine</text>
  <text x="196" y="88" font-size="10">Montagne</text>
</svg>
""".strip(),
        "exercises": [
            qcm("Le relief est...", ["la forme du terrain", "la couleur du ciel", "la vitesse du vent"], "la forme du terrain"),
            short("Question ouverte : cite deux types de relief.", "plaine et montagne"),
            short("Activité de dessin : dessine une plaine et une montagne.", "dessin réalisé"),
            qcm("Une plaine est plutôt...", ["plate", "très pentue", "sous l’eau"], "plate"),
            short("Question de compréhension : où est-il plus facile de faire une route ?", "en plaine"),
            short("Activité d'application : classe ces mots (colline, plaine, montagne).", "classement correct"),
            short("Question ouverte : que vois-tu dans une région de montagne ?", "pentes"),
            short("Activité de dessin : colorie un paysage selon le relief.", "dessin colorié"),
            qcm("Le relief influence aussi...", ["les paysages", "les notes scolaires", "les chansons"], "les paysages"),
            short("Activité d'application : relie type de relief et description.", "liaisons correctes"),
        ],
    },
    {
        "theme": "CALENDRIER",
        "title": "Le calendrier",
        "content": """
<h2 style="color:#0f766e">Le calendrier</h2>
<p>Le calendrier sert à organiser le temps.</p>
<p>Il montre les jours, les semaines et les mois.</p>
<p>Une année compte 12 mois.</p>
<p>Le calendrier aide à connaître les dates importantes.</p>
<p>On l’utilise pour l’école, les fêtes et les rendez-vous.</p>
<p>Chaque mois a un nombre de jours précis.</p>
<p>Le calendrier permet de planifier des activités.</p>
<p>Il aide à se repérer dans le passé et l’avenir.</p>
<p>On peut apprendre les noms des mois avec le calendrier.</p>
<p><strong>À retenir :</strong> le calendrier est un outil pour se repérer dans le temps.</p>
<svg width="320" height="210" viewBox="0 0 320 210" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:6px;">
  <rect x="35" y="25" width="250" height="160" fill="white" stroke="#0f766e" stroke-width="3"/>
  <rect x="35" y="25" width="250" height="30" fill="#bfdbfe"/>
  <text x="138" y="45" font-size="12">Calendrier</text>
  <line x1="35" y1="80" x2="285" y2="80" stroke="#cbd5e1"/>
  <line x1="35" y1="110" x2="285" y2="110" stroke="#cbd5e1"/>
  <line x1="35" y1="140" x2="285" y2="140" stroke="#cbd5e1"/>
  <line x1="85" y1="55" x2="85" y2="185" stroke="#cbd5e1"/>
  <line x1="135" y1="55" x2="135" y2="185" stroke="#cbd5e1"/>
  <line x1="185" y1="55" x2="185" y2="185" stroke="#cbd5e1"/>
  <line x1="235" y1="55" x2="235" y2="185" stroke="#cbd5e1"/>
</svg>
""".strip(),
        "exercises": [
            qcm("Le calendrier sert à...", ["organiser le temps", "dessiner", "mesurer le vent"], "organiser le temps"),
            short("Question ouverte : combien de mois dans une année ?", "12"),
            short("Activité de dessin : dessine un mini-calendrier du mois.", "dessin réalisé"),
            qcm("Une semaine a...", ["7 jours", "10 jours", "12 jours"], "7 jours"),
            short("Question de compréhension : pourquoi utiliser un calendrier ?", "se repérer"),
            short("Activité d'application : entoure la date d’aujourd’hui.", "date entourée"),
            short("Question ouverte : cite 3 mois de l’année.", "janvier février mars"),
            short("Activité de dessin : écris les jours de la semaine.", "jours écrits"),
            qcm("Le calendrier montre aussi...", ["les mois", "les nuages", "les montagnes"], "les mois"),
            short("Activité d'application : place ton anniversaire dans un mois.", "placement correct"),
        ],
    },
    {
        "theme": "SAISON_SECHE_FROIDE",
        "title": "La saison sèche (froide)",
        "content": """
<h2 style="color:#0f766e">La saison sèche (froide)</h2>
<p>Dans certaines régions, la saison sèche peut être fraîche.</p>
<p>Il pleut peu ou pas pendant cette période.</p>
<p>L’air peut être plus sec et parfois poussiéreux.</p>
<p>Les matinées et les nuits peuvent être plus froides.</p>
<p>On adapte ses vêtements selon la température.</p>
<p>La saison sèche influence les activités agricoles.</p>
<p>On observe souvent un ciel clair.</p>
<p>Il faut continuer à boire de l’eau même quand il fait frais.</p>
<p>Cette saison fait partie du rythme annuel.</p>
<p><strong>À retenir :</strong> la saison sèche froide combine peu de pluie et fraîcheur.</p>
<svg width="320" height="210" viewBox="0 0 320 210" xmlns="http://www.w3.org/2000/svg" style="background:#e0f2fe;border:1px solid #7dd3fc;border-radius:12px;padding:6px;">
  <circle cx="45" cy="40" r="14" fill="#fef08a"/>
  <rect x="0" y="145" width="320" height="65" fill="#bbf7d0"/>
  <path d="M100 145 L130 95 L160 145" fill="#94a3b8"/>
  <path d="M170 145 L205 85 L240 145" fill="#64748b"/>
  <text x="18" y="70" font-size="10">Ciel clair</text>
  <text x="210" y="38" font-size="10">Saison sèche</text>
</svg>
""".strip(),
        "exercises": [
            qcm("Pendant la saison sèche, il...", ["pleut beaucoup", "pleut peu", "neige"], "pleut peu"),
            short("Question ouverte : comment est l’air en saison sèche ?", "sec"),
            short("Activité de dessin : dessine un paysage de saison sèche.", "dessin réalisé"),
            qcm("La saison sèche froide peut avoir des matinées...", ["chaudes", "fraîches", "orageuses"], "fraîches"),
            short("Question de compréhension : pourquoi changer de vêtements ?", "s’adapter à la température"),
            short("Activité d'application : note 2 activités de saison sèche.", "activités pertinentes"),
            short("Question ouverte : le ciel est souvent comment ?", "clair"),
            short("Activité de dessin : colorie un ciel de saison sèche.", "dessin colorié"),
            qcm("Même quand il fait frais, il faut...", ["boire de l’eau", "ne rien boire", "courir toujours"], "boire de l’eau"),
            short("Activité d'application : compare saison sèche et saison pluvieuse.", "comparaison correcte"),
        ],
    },
]


class Command(BaseCommand):
    help = "Crée ou remplace CE1 > Géographie avec 10 leçons et 10 exercices par leçon."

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
            Q(name__iexact="Géographie") | Q(name__iexact="Geographie")
        )
        lessons_qs = Lesson.objects.filter(subject__in=subjects_qs)
        Exercise.objects.filter(lesson__in=lessons_qs).delete()
        lessons_qs.delete()
        subjects_qs.delete()

        subject = Subject.objects.create(level=level, name="Géographie")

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

        self.stdout.write(self.style.SUCCESS("CE1 > Géographie mis à jour"))
        self.stdout.write(f"Leçons créées: {lessons_created}")
        self.stdout.write(f"Exercices créés: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
