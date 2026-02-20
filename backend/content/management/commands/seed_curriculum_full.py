import random
import re

from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


LEVELS_DEF = [
    ("PRIMARY", "CP1", 1),
    ("PRIMARY", "CP2", 2),
    ("PRIMARY", "CE1", 3),
    ("PRIMARY", "CE2", 4),
    ("PRIMARY", "CM1", 5),
    ("PRIMARY", "CM2", 6),
    ("MIDDLE", "6e", 10),
    ("MIDDLE", "5e", 11),
    ("MIDDLE", "4e", 12),
    ("MIDDLE", "3e", 13),
    ("HIGH", "2nde", 20),
    ("HIGH", "1ere", 21),
    ("HIGH", "Tle", 22),
]


SUBJECTS_BY_LEVEL = {
    "CP1": [
        "Langage",
        "Ecriture",
        "Copie",
        "Dessin",
        "Operations",
        "Dictee",
    ],
    "CP2": [
        "Langage",
        "Ecriture",
        "Copie",
        "Dessin",
        "Operations",
        "Dictee",
    ],
    "CE1": [
        "Exercice d observation",
        "Histoire",
        "Geographie",
        "Arithmetique",
        "Grammaire",
        "Conjugaison",
        "Expression ecrite",
        "Expression orale",
        "Geometrie",
        "Systeme metrique",
        "Probleme",
        "Orthographe",
        "Vocabulaire",
    ],
    "CE2": [
        "Exercice d observation",
        "Histoire",
        "Geographie",
        "Arithmetique",
        "Grammaire",
        "Conjugaison",
        "Expression ecrite",
        "Expression orale",
        "Geometrie",
        "Systeme metrique",
        "Probleme",
        "Orthographe",
        "Vocabulaire",
    ],
    "CM1": [
        "Histoire",
        "Geographie",
        "Redaction",
        "Science",
        "Probleme",
        "Operations",
        "Orthographe",
        "Grammaire",
        "Dictee",
        "Puericulture",
        "Vocabulaire",
    ],
    "CM2": [
        "Histoire",
        "Geographie",
        "Redaction",
        "Science",
        "Probleme",
        "Operations",
        "Orthographe",
        "Grammaire",
        "Dictee",
        "Puericulture",
        "Vocabulaire",
    ],
    "6e": [
        "Francais",
        "Anglais",
        "Maths",
        "Education civique",
        "SVT",
        "Histoire",
        "Geographie",
    ],
    "5e": [
        "Francais",
        "Anglais",
        "Maths",
        "Education civique",
        "SVT",
        "Histoire",
        "Geographie",
    ],
    "4e": [
        "Anglais",
        "Allemand",
        "Physique-Chimie",
        "Maths",
        "Education civique",
        "SVT",
        "Histoire",
        "Geographie",
    ],
    "3e": [
        "Anglais",
        "Allemand",
        "Physique-Chimie",
        "Maths",
        "Education civique",
        "SVT",
        "Histoire",
        "Geographie",
    ],
    "2nde": [
        "Anglais",
        "Philosophie",
        "Histoire",
        "Geographie",
        "SVT",
        "Physique-Chimie",
        "Maths",
        "Education civique",
    ],
    "1ere": [
        "Anglais",
        "Philosophie",
        "Histoire",
        "Geographie",
        "SVT",
        "Physique-Chimie",
        "Maths",
        "Education civique",
    ],
    "Tle": [
        "Anglais",
        "Philosophie",
        "Histoire",
        "Geographie",
        "SVT",
        "Physique-Chimie",
        "Maths",
        "Education civique",
    ],
}


SUBJECT_TOPICS = {
    "Francais": [
        "Lecture active et comprehension",
        "Vocabulaire du quotidien",
        "Orthographe des mots frequents",
        "Conjugaison au present",
        "Conjugaison au passe compose",
        "Grammaire de la phrase simple",
        "Expression orale claire",
        "Production ecrite guidee",
        "Analyse de texte court",
        "Argumentation simple",
    ],
    "Langage": [
        "Prendre la parole en classe",
        "Ecoute active et reformulation",
        "Nommer les objets du quotidien",
        "Construire des phrases simples",
        "Comprendre une consigne orale",
        "Dialoguer avec respect",
        "Reciter un court texte",
        "Raconter une experience vecue",
    ],
    "Ecriture": [
        "Tracer les lettres minuscules",
        "Tracer les lettres majuscules",
        "Former des syllabes simples",
        "Copier des mots lisibles",
        "Respecter les lignes et interlignes",
        "Ecrire une phrase courte",
        "Ameliorer la tenue du cahier",
        "Produire une mini phrase guidee",
    ],
    "Copie": [
        "Copier sans omission",
        "Respecter la ponctuation",
        "Copier en gardant le sens",
        "Copier rapidement et proprement",
        "Verifier et corriger sa copie",
        "Reproduire une consigne",
        "Copier un court paragraphe",
        "Autoevaluation de la copie",
    ],
    "Operations": [
        "Compter jusqu a 100",
        "Addition simple",
        "Soustraction simple",
        "Calcul mental rapide",
        "Comparer des nombres",
        "Petits problemes numeriques",
        "Lecture des nombres",
        "Operations de base en contexte",
    ],
    "Dictee": [
        "Dictee de mots usuels",
        "Dictee de groupes de mots",
        "Dictee de phrases courtes",
        "Ecoute et transcription",
        "Orthographe des sons frequents",
        "Ponctuation de base",
        "Relecture et correction",
        "Dictee preparee",
    ],
    "Arithmetique": [
        "Nombres entiers",
        "Operations fondamentales",
        "Calcul mental",
        "Partages et groupements",
        "Problemes arithmetiques",
        "Comparaison de quantites",
        "Reperes numeriques",
        "Strategies de calcul",
    ],
    "Conjugaison": [
        "Verbes du premier groupe",
        "Present de l indicatif",
        "Passe compose simple",
        "Futur proche",
        "Accord sujet verbe",
        "Verbes frequents",
        "Conjuguer en contexte",
        "Correction des erreurs",
    ],
    "Expression ecrite": [
        "Ecrire une phrase correcte",
        "Decrire une image",
        "Raconter un fait simple",
        "Relier des idees",
        "Utiliser le vocabulaire adapte",
        "Organiser un petit texte",
        "Reviser son ecrit",
        "Produire une courte redaction",
    ],
    "Expression orale": [
        "Parler avec clarte",
        "Decrire une situation",
        "Poser des questions pertinentes",
        "Repondre avec precision",
        "Presenter un petit expose",
        "Argumenter simplement",
        "Prendre la parole en groupe",
        "Ecouter et rebondir",
    ],
    "Geometrie": [
        "Figures de base",
        "Lignes et segments",
        "Angles simples",
        "Perimetre",
        "Aire intuitive",
        "Construction geometrique",
        "Symetrie",
        "Resolution de problemes geometriques",
    ],
    "Systeme metrique": [
        "Longueurs",
        "Masses",
        "Capacites",
        "Temps",
        "Conversions simples",
        "Mesures dans la vie courante",
        "Outils de mesure",
        "Problemes metriques",
    ],
    "Probleme": [
        "Lire et comprendre un enonce",
        "Identifier les donnees",
        "Choisir la bonne operation",
        "Resoudre et justifier",
        "Verifier le resultat",
        "Problemes de la vie courante",
        "Schemas et representations",
        "Strategies de resolution",
    ],
    "Orthographe": [
        "Orthographe lexicale",
        "Accords simples",
        "Ponctuation utile",
        "Homophones frequents",
        "Majuscules et noms propres",
        "Relecture efficace",
        "Correction d erreurs",
        "Automatisation des regles",
    ],
    "Vocabulaire": [
        "Mots du quotidien",
        "Familles de mots",
        "Synonymes et antonymes",
        "Sens propre et figure",
        "Champ lexical",
        "Definition en contexte",
        "Enrichir son lexique",
        "Utiliser les mots nouveaux",
    ],
    "Redaction": [
        "Construire un paragraphe",
        "Introduire un texte",
        "Enchainer les idees",
        "Conclure clairement",
        "Rediger un recit",
        "Rediger une description",
        "Corriger et ameliorer",
        "Production ecrite complete",
    ],
    "Science": [
        "Observation scientifique",
        "Corps humain et hygiene",
        "Plantes et animaux",
        "Matiere et energie",
        "Eau air et environnement",
        "Experimentation simple",
        "Sante et prevention",
        "Sciences dans la vie quotidienne",
    ],
    "Puericulture": [
        "Soins de base de l enfant",
        "Hygiene et proprete",
        "Alimentation equilibree",
        "Prevention des risques",
        "Securite domestique",
        "Developpement de l enfant",
        "Solidarite familiale",
        "Responsabilite communautaire",
    ],
    "Mathematiques": [
        "Nombres et calcul mental",
        "Additions et soustractions posees",
        "Multiplication et division",
        "Fractions et decimaux",
        "Proportionnalite",
        "Geometrie plane",
        "Mesures et unites",
        "Problemes de la vie courante",
        "Statistiques elementaires",
        "Raisonnement logique",
    ],
    "Histoire": [
        "Reperes du temps historique",
        "Histoire locale et nationale",
        "Grandes figures historiques",
        "Civilisations africaines",
        "Organisation des societes",
        "Citoyennete et memoire",
        "Chronologie et sources",
        "Lecture de documents historiques",
        "Transformations sociales",
        "Patrimoine culturel",
    ],
    "Geographie": [
        "Lecture de carte",
        "Reliefs et paysages",
        "Population et mobilites",
        "Ressources naturelles",
        "Climat et saisons",
        "Territoire du Burkina Faso",
        "Afrique de l Ouest",
        "Developpement durable local",
        "Urbanisation et ruralite",
        "Risques environnementaux",
    ],
    "Observation scientifique": [
        "Le vivant autour de nous",
        "Eau et hygiene",
        "Nutrition et sante",
        "Air et respiration",
        "Forces et mouvements simples",
        "Matiere et transformations",
        "Protection de l environnement",
        "Techniques d observation",
        "Cycle de vie des plantes",
        "Energie dans la vie courante",
    ],
    "Education civique et morale": [
        "Respect et responsabilite",
        "Regles de vie en classe",
        "Droits et devoirs",
        "Paix et solidarite",
        "Citoyennete locale",
        "Valeurs republicaines",
        "Prevention des conflits",
        "Protection de l enfant",
        "Engagement communautaire",
        "Ethique numerique",
    ],
    "TIC": [
        "Prise en main d un ordinateur",
        "Securite numerique de base",
        "Recherche d information",
        "Saisie et mise en page",
        "Presentation simple",
        "Usage responsable d internet",
        "Communication numerique",
        "Organisation des fichiers",
        "Initiation a la programmation",
        "Projet numerique scolaire",
    ],
    "Anglais": [
        "Greetings and introductions",
        "Daily routines",
        "School vocabulary",
        "Asking and giving directions",
        "Talking about past events",
        "Describing people and places",
        "Expressing opinions",
        "Reading short texts",
        "Listening and comprehension",
        "Writing simple paragraphs",
    ],
    "SVT": [
        "Cellule et organisation du vivant",
        "Nutrition et digestion",
        "Respiration et circulation",
        "Reproduction et heredite",
        "Ecosystemes et biodiversite",
        "Sante et prevention",
        "Sol et agriculture",
        "Evolution du vivant",
        "Corps humain et regulation",
        "Demarche experimentale",
    ],
    "Histoire-Geographie": [
        "Reperes historiques essentiels",
        "Lecture de cartes et territoires",
        "Populations et developpement",
        "Afrique et monde contemporain",
        "Citoyennete et institutions",
        "Patrimoine et identites",
        "Ressources et amenagements",
        "Dynamiques urbaines",
        "Mobilites et echanges",
        "Defis environnementaux",
    ],
    "Education civique": [
        "Regles de vie collective",
        "Droits et devoirs",
        "Citoyennete responsable",
        "Paix et tolerance",
        "Institutions publiques",
        "Participation communautaire",
        "Ethique et respect",
        "Engagement citoyen",
    ],
    "Maths": [
        "Nombres et calcul",
        "Fractions et decimaux",
        "Equations simples",
        "Geometrie",
        "Proportionnalite",
        "Statistiques",
        "Fonctions elementaires",
        "Problemes mathematiques",
    ],
    "Physique-Chimie": [
        "Mesures et unites",
        "Mecanique de base",
        "Electricite",
        "Transformation chimique",
        "Solutions et melanges",
        "Energie",
        "Ondes et lumiere",
        "Securite experimentale",
    ],
    "Allemand": [
        "Sich vorstellen",
        "Schule und Alltag",
        "Freizeit und Kultur",
        "Familie und Beziehungen",
        "Reisen und Orientierung",
        "Vergangenheit erzählen",
        "Gesundheit und Umwelt",
        "Medien und Kommunikation",
        "Beruf und Zukunft",
        "Interkultureller Dialog",
    ],
    "Philosophie": [
        "La conscience",
        "La liberte",
        "Le devoir",
        "La justice",
        "La verite",
        "La culture",
        "La technique",
        "La religion",
        "L Etat et le pouvoir",
        "Le bonheur",
    ],
    "Dessin": [
        "Observation des formes",
        "Lignes et contours",
        "Couleurs et harmonies",
        "Perspective simple",
        "Composition d image",
        "Expression artistique locale",
        "Affiche educative",
        "Croquis du quotidien",
        "Illustration d une histoire",
        "Projet creatif collectif",
    ],
    "Activites d eveil": [
        "Corps et hygiene",
        "Jeux educatifs",
        "Environnement proche",
        "Langage et expression",
        "Observation du quotidien",
        "Travaux manuels",
        "Initiation scientifique",
        "Valeurs sociales",
        "Securite de l enfant",
        "Creativite et cooperation",
    ],
    "Observation": [
        "Observer et decrire",
        "Cycle de l eau",
        "Animaux familiers",
        "Plantes utiles",
        "Sante et prevention",
        "Environnement scolaire",
        "Meteo locale",
        "Objets et matieres",
        "Hygeine et proprete",
        "Gestes ecocitoyens",
    ],
}


GENERIC_TOPICS = [
    "Notions essentielles",
    "Application guidee",
    "Methodes et astuces",
    "Exercices progressifs",
    "Resolution de problemes",
    "Projet pratique",
    "Revision active",
    "Evaluation formative",
    "Renforcement des acquis",
    "Ouverture culturelle",
]


def level_profile(level_name):
    if level_name in {"CP1", "CP2", "CE1", "CE2", "CM1", "CM2"}:
        return {
            "tone": "simple et concret",
            "difficulty": 2,
            "verb": "observer, comprendre puis appliquer",
        }
    if level_name in {"6e", "5e", "4e", "3e"}:
        return {
            "tone": "progressif et structure",
            "difficulty": 3,
            "verb": "raisonner, expliquer puis s entrainer",
        }
    return {
        "tone": "analytique et argumente",
        "difficulty": 4,
        "verb": "analyser, justifier puis transferer",
    }


def tagify(value):
    token = re.sub(r"[^A-Za-z0-9]+", "_", str(value).strip().upper()).strip("_")
    return token or "GENERIC"


def clean_for_text(value):
    return re.sub(r"\s+", " ", str(value).strip())


PRIMARY_LEVELS = {"CP1", "CP2", "CE1", "CE2", "CM1", "CM2"}
MIDDLE_LEVELS = {"6e", "5e", "4e", "3e"}


def lesson_topics_for_subject(level_name, subject_name, count=8):
    if subject_name == "Operations":
        if level_name in PRIMARY_LEVELS:
            return [
                "Addition sans retenue",
                "Addition avec retenue",
                "Soustraction sans retenue",
                "Soustraction avec retenue",
                "Multiplication simple",
                "Division partage",
                "Problemes en texte",
                "Calcul mental quotidien",
            ][:count]
        if level_name in MIDDLE_LEVELS:
            return [
                "Operations sur entiers",
                "Operations sur decimaux",
                "Priorites operatoires",
                "Problemes numeriques",
                "Calcul litteral simple",
                "Calcul mental rapide",
                "Proportionnalite",
                "Applications pratiques",
            ][:count]
        return [
            "Techniques de calcul avancees",
            "Calcul algebrique",
            "Encadrement et approximation",
            "Problemes appliques",
            "Methodes de verification",
            "Calcul mental optimise",
            "Strategies de resolution",
            "Revision des operations",
        ][:count]

    if subject_name == "Anglais":
        if level_name in PRIMARY_LEVELS:
            return [
                "Greetings and introductions",
                "Colors and numbers",
                "School objects",
                "My family",
                "Daily actions",
                "Simple classroom questions",
                "Days and time",
                "Short oral practice",
            ][:count]
        if level_name in MIDDLE_LEVELS:
            return [
                "Present simple",
                "Daily routine vocabulary",
                "Question forms",
                "Short dialogues",
                "Past simple introduction",
                "Reading short texts",
                "Word order in sentences",
                "Writing guided paragraphs",
            ][:count]
        return [
            "Tenses overview",
            "Present perfect vs past simple",
            "Conditional basics",
            "Formal and informal writing",
            "Argumentative speaking",
            "Reading comprehension strategies",
            "Grammar consolidation",
            "Exam style practice",
        ][:count]

    pool = SUBJECT_TOPICS.get(subject_name, GENERIC_TOPICS)
    if len(pool) >= count:
        return pool[:count]
    values = list(pool)
    while len(values) < count:
        values.extend(GENERIC_TOPICS)
    return values[:count]


def build_lesson_html(level_name, subject_name, topic, lesson_index):
    profile = level_profile(level_name)
    objectives = [
        f"Identifier les idees cles de '{topic}' en {subject_name}.",
        f"Appliquer la methode attendue avec un raisonnement {profile['tone']}.",
        "Verifier ses acquis avec des exercices adaptes au contexte du Burkina Faso.",
    ]

    explication = (
        f"Dans cette lecon de {subject_name} ({level_name}), nous abordons '{topic}' avec un langage clair. "
        f"L eleve apprend a {profile['verb']} en s appuyant sur des situations scolaires et communautaires."
    )
    explication2 = (
        "La progression se fait par etapes: observation de la situation, mise en evidence de la regle, "
        "puis entrainement autonome. Cette demarche favorise la confiance et la reussite."
    )

    examples = [
        f"Exemple 1: en classe de {level_name}, l enseignant propose une situation de vie reelle pour introduire '{topic}'.",
        f"Exemple 2: l eleve mobilise la notion de '{topic}' pour resoudre une tache pratique liee a {subject_name}.",
    ]
    methode = [
        "Etape 1: lire la consigne et identifier la notion essentielle.",
        "Etape 2: appliquer la regle avec une demarche claire.",
        "Etape 3: verifier le resultat et corriger si besoin.",
    ]
    if subject_name == "Operations":
        methode = [
            "Etape 1: reperer les donnees et le type d operation.",
            "Etape 2: poser le calcul proprement (sans ou avec retenue selon le cas).",
            "Etape 3: controler le resultat par calcul mental ou operation inverse.",
        ]
    if subject_name == "Anglais":
        methode = [
            "Step 1: identify key words in the sentence.",
            "Step 2: choose the right tense and word order.",
            "Step 3: read again and correct grammar and spelling.",
        ]

    a_retenir = (
        f"Retenir: dans {subject_name}, la notion '{topic}' doit etre appliquee avec une methode simple et reguliere."
    )
    erreurs = (
        "Erreurs frequentes: oublier la consigne, sauter des etapes, ne pas verifier la reponse finale."
    )
    if subject_name == "Operations":
        erreurs = (
            "Erreurs frequentes: oubli des retenues, mauvais alignement des chiffres, confusion entre addition et soustraction."
        )
    if subject_name == "Anglais":
        erreurs = (
            "Erreurs frequentes: ordre des mots incorrect, oubli du -s a la 3e personne, confusion des temps."
        )

    mini_exos = [
        f"Mini-exercice 1: applique '{topic}' sur un exemple tres court.",
        f"Mini-exercice 2: explique ta demarche en une phrase simple.",
    ]

    resume_lines = [
        f"Lecon {lesson_index}: {topic}.",
        "On retient la regle principale et son utilite.",
        "On applique la methode pas a pas.",
        "On corrige les erreurs frequentes avec des exemples.",
        "On se prepare aux exercices pour consolider les acquis.",
    ]

    return (
        f"<h1>Lecon {lesson_index} - {topic}</h1>"
        f"<section class='my-3 rounded-xl border border-slate-300 bg-slate-100 p-3'>"
        f"<p><strong>Niveau:</strong> {level_name} | <strong>Matiere:</strong> {subject_name} | <strong>Lecon:</strong> {lesson_index}</p>"
        f"</section>"
        f"<section class='my-4 rounded-xl border border-sky-200 bg-sky-50 p-4'>"
        f"<h2 class='mb-2 font-semibold text-sky-900'>Objectifs</h2>"
        f"<ul class='list-disc pl-5'><li>{objectives[0]}</li><li>{objectives[1]}</li><li>{objectives[2]}</li></ul>"
        f"</section>"
        f"<section class='my-4 rounded-xl border border-emerald-200 bg-emerald-50 p-4'>"
        f"<h2 class='mb-2 font-semibold text-emerald-900'>Explication simple</h2>"
        f"<p>{explication}</p><p class='mt-2'>{explication2}</p>"
        f"</section>"
        f"<section class='my-4 rounded-xl border border-indigo-200 bg-indigo-50 p-4'>"
        f"<h2 class='mb-2 font-semibold text-indigo-900'>Methode / Etapes</h2>"
        f"<ol class='list-decimal pl-5'><li>{methode[0]}</li><li>{methode[1]}</li><li>{methode[2]}</li></ol>"
        f"</section>"
        f"<section class='my-4 rounded-xl border border-violet-200 bg-violet-50 p-4'>"
        f"<h2 class='mb-2 font-semibold text-violet-900'>Exemples</h2>"
        f"<ol class='list-decimal pl-5'><li>{examples[0]}</li><li>{examples[1]}</li></ol>"
        f"</section>"
        f"<section class='my-4 rounded-xl border border-teal-200 bg-teal-50 p-4'>"
        f"<h2 class='mb-2 font-semibold text-teal-900'>A retenir</h2><p>{a_retenir}</p>"
        f"</section>"
        f"<section class='my-4 rounded-xl border border-rose-200 bg-rose-50 p-4'>"
        f"<h2 class='mb-2 font-semibold text-rose-900'>Erreurs frequentes</h2><p>{erreurs}</p>"
        f"</section>"
        f"<section class='my-4 rounded-xl border border-cyan-200 bg-cyan-50 p-4'>"
        f"<h2 class='mb-2 font-semibold text-cyan-900'>Mini-exercices rapides</h2>"
        f"<ul class='list-disc pl-5'><li>{mini_exos[0]}</li><li>{mini_exos[1]}</li></ul>"
        f"</section>"
        f"<section class='my-4 rounded-xl border border-amber-200 bg-amber-50 p-4'>"
        f"<h2 class='mb-2 font-semibold text-amber-900'>Resume</h2>"
        f"<p>{'<br/>'.join(resume_lines)}</p>"
        f"</section>"
    )


def build_lesson_description(level_name, subject_name, topic):
    return (
        f"Lecon {level_name} en {subject_name}: comprendre '{topic}' avec des mots simples, "
        "des exemples concrets et des activites progressives."
    )


def build_visual_assets(level_name, subject_name, topic):
    base_alt = f"{subject_name} {level_name} - {topic}"
    return [
        {
            "kind": "illustration",
            "title": f"Illustration: {topic}",
            "alt": base_alt,
            "caption": "Observe l image puis explique ce que tu vois.",
            "inline_svg": (
                "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
                "<rect width='320' height='180' fill='#ecfeff'/>"
                "<circle cx='58' cy='48' r='20' fill='#fde047'/>"
                "<rect x='28' y='98' width='264' height='56' rx='10' fill='#bfdbfe'/>"
                "<text x='36' y='132' font-size='16' fill='#0f172a'>"
                f"{subject_name} - {topic}"
                "</text></svg>"
            ),
        },
        {
            "kind": "map",
            "title": f"Carte simple: {topic}",
            "alt": f"Carte pour {base_alt}",
            "caption": "Repere les lieux importants sur la carte.",
            "inline_svg": (
                "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
                "<rect width='320' height='180' fill='#f8fafc'/>"
                "<rect x='24' y='24' width='272' height='132' fill='none' stroke='#0f766e' stroke-width='4'/>"
                "<line x1='24' y1='90' x2='296' y2='90' stroke='#334155' stroke-width='3'/>"
                "<line x1='160' y1='24' x2='160' y2='156' stroke='#334155' stroke-width='3'/>"
                "<circle cx='110' cy='68' r='12' fill='#f97316'/>"
                "<circle cx='212' cy='118' r='12' fill='#2563eb'/>"
                f"<text x='34' y='170' font-size='14' fill='#0f172a'>Carte {level_name}</text>"
                "</svg>"
            ),
        },
    ]


def build_qcm(level_name, subject_name, topic, index, rng):
    if subject_name == "Operations":
        a = 8 + index + rng.randint(0, 9)
        b = 3 + index + rng.randint(0, 6)
        operation = "+" if index <= 2 else "-" if index <= 4 else "x"
        if operation == "+":
            correct_value = str(a + b)
        elif operation == "-":
            if b > a:
                a, b = b, a
            correct_value = str(a - b)
        else:
            a = 2 + (index % 4)
            b = 3 + (index % 5)
            correct_value = str(a * b)
        choices = [correct_value, str(int(correct_value) + 1), str(max(0, int(correct_value) - 1)), str(int(correct_value) + 2)]
        rng.shuffle(choices)
        return {
            "question": f"QCM {index}: Calcule {a} {operation} {b}.",
            "choices": choices,
            "correct": correct_value,
            "hint": "Pose l operation et verifie ton resultat par calcul mental.",
        }

    if subject_name == "Anglais":
        pairs = [
            ("bonjour", "hello"),
            ("merci", "thank you"),
            ("ecole", "school"),
            ("livre", "book"),
            ("eau", "water"),
            ("famille", "family"),
        ]
        fr, en = pairs[(index - 1) % len(pairs)]
        choices = [en, "house", "teacher", "window"]
        rng.shuffle(choices)
        return {
            "question": f"QCM {index}: Choisis la bonne traduction anglaise de '{fr}'.",
            "choices": choices,
            "correct": en,
            "hint": "Repere le mot appris dans le vocabulaire de la lecon.",
        }

    correct = f"{topic}: appliquer correctement la regle principale."
    distractors = [
        f"{subject_name}: ignorer la consigne puis improviser.",
        f"{topic}: memoriser sans verifier la comprehension.",
        "Choisir une reponse au hasard sans justification.",
    ]
    choices = [correct] + distractors
    rng.shuffle(choices)
    return {
        "question": f"QCM {index}: En {subject_name}, quelle proposition correspond le mieux a '{topic}' ?",
        "choices": choices,
        "correct": correct,
        "hint": "Relis la methode et l exemple corrige avant de choisir.",
    }


def build_short(level_name, subject_name, topic, index, rng):
    if subject_name == "Operations":
        a = 12 + index
        b = 2 + index
        if index <= 2:
            question = f"Reponse courte {index}: Donne le resultat de {a} + {b}."
            correct = str(a + b)
        else:
            question = f"Reponse courte {index}: Donne le resultat de {a} - {b}."
            correct = str(a - b)
        return {
            "question": question,
            "correct": correct,
            "hint": "Ecris les chiffres par colonnes puis calcule calmement.",
        }

    if subject_name == "Anglais":
        prompts = [
            ("Traduis en anglais: je m appelle Ali.", "my name is ali"),
            ("Traduis en anglais: j aime l ecole.", "i like school"),
            ("Mets les mots dans l ordre: is / this / my / book", "this is my book"),
            ("Complete: She ___ to school every day.", "goes"),
        ]
        prompt, correct = prompts[index - 1]
        return {
            "question": f"Reponse courte {index}: {prompt}",
            "correct": correct,
            "hint": "Relis la regle du present simple et l ordre sujet-verbe-complement.",
        }

    return {
        "question": f"Reponse courte {index}: Explique en 2 a 4 phrases comment appliquer '{topic}' en {subject_name}.",
        "correct": f"Pour '{topic}', j applique la methode par etapes et je verifie la reponse finale.",
        "hint": "Fais une phrase sur la methode puis une phrase sur la verification.",
    }


class Command(BaseCommand):
    help = "Seed complet du curriculum Burkina Faso (levels, subjects, lessons, exercises)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--append",
            action="store_true",
            help="Ajoute des donnees sans supprimer les lessons/exercises existants des matieres cibles.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        append_mode = options.get("append", False)

        level_objects = {}
        for category, level_name, order in LEVELS_DEF:
            level, _ = Level.objects.get_or_create(
                name=level_name,
                defaults={"order": order, "category": category},
            )
            if level.order != order or level.category != category:
                level.order = order
                level.category = category
                level.save(update_fields=["order", "category"])
            level_objects[level_name] = level

        Level.objects.exclude(name__in=level_objects.keys()).delete()

        created_subjects = 0
        created_lessons = 0
        created_exercises = 0
        deleted_subjects = 0
        deleted_lessons = 0
        deleted_exercises = 0

        for level_name, subject_names in SUBJECTS_BY_LEVEL.items():
            level = level_objects[level_name]
            stale_subjects_qs = Subject.objects.filter(level=level).exclude(name__in=subject_names)
            removed_count = stale_subjects_qs.count()
            stale_subjects_qs.delete()
            deleted_subjects += removed_count
            for subject_name in subject_names:
                subject, subject_created = Subject.objects.get_or_create(level=level, name=subject_name)
                if subject_created:
                    created_subjects += 1

                if not append_mode:
                    ex_deleted, _ = Exercise.objects.filter(lesson__subject=subject).delete()
                    ls_deleted, _ = Lesson.objects.filter(subject=subject).delete()
                    deleted_exercises += ex_deleted
                    deleted_lessons += ls_deleted

                topics = lesson_topics_for_subject(level_name, subject_name, count=8)

                for idx, topic in enumerate(topics, start=1):
                    title = clean_for_text(f"{subject_name} - {topic} ({level_name})")
                    content = build_lesson_html(level_name, subject_name, topic, idx)
                    lesson = Lesson.objects.create(title=title, content=content, subject=subject)
                    lesson.description = build_lesson_description(level_name, subject_name, topic)
                    lesson.visual_assets_json = build_visual_assets(level_name, subject_name, topic)
                    lesson.save(update_fields=["description", "visual_assets_json"])
                    created_lessons += 1

                    curriculum_tag = (
                        f"BF_{tagify(level_name)}_{tagify(subject_name)}_{tagify(topic)}"[:120]
                    )
                    rng = random.Random(f"{level_name}|{subject_name}|{topic}|{idx}")
                    qcm_to_create = []
                    qcm_difficulties = [1, 1, 2, 2, 3, 3]
                    for q in range(1, 7):
                        qcm = build_qcm(level_name, subject_name, topic, q, rng)
                        qcm_to_create.append(
                            Exercise(
                                lesson=lesson,
                                type=Exercise.TYPE_QCM,
                                question=qcm["question"],
                                choices_json=qcm["choices"],
                                correct_answer=qcm["correct"],
                                difficulty=qcm_difficulties[q - 1],
                                curriculum_tag=curriculum_tag,
                                ai_reason=qcm["hint"],
                            )
                        )

                    short_to_create = []
                    short_difficulties = [4, 4, 5, 5]
                    short_interactions = [
                        Exercise.INTERACTION_OPEN,
                        Exercise.INTERACTION_COMPREHENSION,
                        Exercise.INTERACTION_APPLICATION,
                        Exercise.INTERACTION_DRAWING,
                    ]
                    for q in range(1, 5):
                        short = build_short(level_name, subject_name, topic, q, rng)
                        short_to_create.append(
                            Exercise(
                                lesson=lesson,
                                type=Exercise.TYPE_SHORT,
                                interaction_type=short_interactions[q - 1],
                                question=short["question"],
                                choices_json=None,
                                correct_answer=short["correct"],
                                difficulty=short_difficulties[q - 1],
                                curriculum_tag=curriculum_tag,
                                ai_reason=short["hint"],
                            )
                        )

                    Exercise.objects.bulk_create(qcm_to_create + short_to_create, batch_size=100)
                    created_exercises += 10

        expected_levels = len(LEVELS_DEF)
        expected_subjects = sum(len(values) for values in SUBJECTS_BY_LEVEL.values())
        expected_lessons = expected_subjects * 8
        expected_exercises = expected_lessons * 10

        current_levels = Level.objects.filter(name__in=SUBJECTS_BY_LEVEL.keys()).count()
        target_subject_qs = Subject.objects.none()
        for level_name, subject_names in SUBJECTS_BY_LEVEL.items():
            target_subject_qs = target_subject_qs | Subject.objects.filter(level__name=level_name, name__in=subject_names)
        current_subjects = target_subject_qs.count()
        current_lessons = Lesson.objects.filter(subject__in=target_subject_qs).count()
        current_exercises = Exercise.objects.filter(lesson__subject__in=target_subject_qs).count()

        self.stdout.write(self.style.SUCCESS("Seed curriculum full termine."))
        self.stdout.write(f"Niveaux attendus: {expected_levels} | en base: {current_levels}")
        self.stdout.write(f"Matieres attendues: {expected_subjects} | en base: {current_subjects}")
        self.stdout.write(f"Lecons attendues: {expected_lessons} | en base: {current_lessons}")
        self.stdout.write(f"Exercices attendus: {expected_exercises} | en base: {current_exercises}")
        self.stdout.write(f"Sujets crees: {created_subjects}")
        self.stdout.write(f"Sujets hors-programme supprimes: {deleted_subjects}")
        self.stdout.write(f"Lecons creees: {created_lessons}")
        self.stdout.write(f"Exercices crees: {created_exercises}")
        if not append_mode:
            self.stdout.write(f"Lecons supprimees (avant regen): {deleted_lessons}")
            self.stdout.write(f"Exercices supprimes (avant regen): {deleted_exercises}")
