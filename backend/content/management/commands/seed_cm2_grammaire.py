from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CM2_GRAMMAIRE"


LESSONS = [
    {
        "theme": "PHRASE_PONCTUATION",
        "title": "La phrase et les signes de ponctuation",
        "summary": "Une phrase exprime une idee complete, commence par une majuscule et se termine par un signe de ponctuation.",
        "keywords": ["phrase", "ponctuation", "majuscule"],
    },
    {
        "theme": "PRONOMS_PERSONNELS",
        "title": "Les pronoms personnels",
        "summary": "Les pronoms personnels remplacent un nom et evitent les repetitions dans les phrases.",
        "keywords": ["pronoms", "personnels", "remplacement"],
    },
    {
        "theme": "PRONOMS_POSSESSIFS",
        "title": "Les pronoms possessifs",
        "summary": "Les pronoms possessifs indiquent l appartenance et remplacent un nom deja connu.",
        "keywords": ["possessifs", "appartenance", "nom"],
    },
    {
        "theme": "PRONOMS_DEMONSTRATIFS",
        "title": "Les pronoms demonstratifs",
        "summary": "Les pronoms demonstratifs designent une personne ou une chose precise deja identifiee.",
        "keywords": ["demonstratifs", "designation", "precision"],
    },
    {
        "theme": "PRONOMS_RELATIFS",
        "title": "Les pronoms relatifs simples",
        "summary": "Les pronoms relatifs relient deux propositions sans repeter le nom.",
        "keywords": ["relatifs", "liaison", "propositions"],
    },
    {
        "theme": "CONJ_COORDINATION",
        "title": "Les conjonctions de coordination",
        "summary": "Les conjonctions de coordination relient des mots ou groupes de meme fonction.",
        "keywords": ["coordination", "liaison", "mots"],
    },
    {
        "theme": "CONJ_SUBORDINATION",
        "title": "Les conjonctions de subordination",
        "summary": "Les conjonctions de subordination introduisent une proposition subordonnee.",
        "keywords": ["subordination", "proposition", "relation"],
    },
    {
        "theme": "PREPOSITIONS",
        "title": "Les prepositions",
        "summary": "Les prepositions introduisent un complement et precisenent des liens de sens.",
        "keywords": ["prepositions", "complements", "liens"],
    },
    {
        "theme": "MOTS_INVARIABLES",
        "title": "Les mots invariables",
        "summary": "Les mots invariables gardent la meme forme, quel que soit le genre ou le nombre.",
        "keywords": ["invariables", "forme", "grammaire"],
    },
    {
        "theme": "COMPLEMENTS_CIRCONSTANCIELS",
        "title": "Les complements circonstanciels de lieu, de temps et de maniere",
        "summary": "Le complement circonstanciel indique ou, quand et comment se deroule l action.",
        "keywords": ["lieu", "temps", "maniere"],
    },
]

PROGRAM_OVERRIDES = {
    "La phrase et les signes de ponctuation": {
        "content": (
            "Une phrase est une suite de mots qui exprime une idee complete. "
            "Elle commence par une majuscule et se termine par un signe de ponctuation. "
            "Les signes de ponctuation principaux sont le point (.), la virgule (,), "
            "le point d interrogation (?), et le point d exclamation (!). "
            "Chaque type de phrase a son propre signe de ponctuation. "
            "Par exemple, une question se termine par un point d interrogation, "
            "une exclamation par un point d exclamation et une affirmation par un point."
        ),
        "exercises": [
            {
                "type": "QCM",
                "question": "Quel signe de ponctuation termine une question ?",
                "options": ["Point", "Point d'exclamation", "Point d'interrogation"],
                "answer": "Point d'interrogation",
            },
            {"type": "open", "question": "Donne un exemple de phrase exclamative.", "answer": "phrase exclamative"},
            {
                "type": "QCM",
                "question": "Quel signe de ponctuation est utilise apres une affirmation ?",
                "options": ["Point", "Virgule", "Point d'interrogation"],
                "answer": "Point",
            },
            {"type": "open", "question": "Ecris une phrase avec un point d'exclamation.", "answer": "point d'exclamation"},
            {
                "type": "QCM",
                "question": "Quelle phrase est correcte ?",
                "options": ["Bonjour!", "bonjour."],
                "answer": "Bonjour!",
            },
            {"type": "open", "question": "Ecris une question avec le mot 'qui'.", "answer": "qui"},
            {
                "type": "activity",
                "question": "Reecris la phrase suivante en ajoutant un signe de ponctuation : 'Elle est gentille'.",
                "answer": "Elle est gentille.",
            },
            {"type": "open", "question": "Ecris une phrase avec une virgule.", "answer": "virgule"},
            {
                "type": "QCM",
                "question": "Quel signe de ponctuation est utilise pour separer des elements dans une liste ?",
                "options": ["Point", "Virgule", "Deux-points"],
                "answer": "Virgule",
            },
            {
                "type": "activity",
                "question": "Transforme la phrase 'Tu as bien travaille' en une phrase interrogative.",
                "answer": "As-tu bien travaille ?",
            },
        ],
    },
    "Les pronoms personnels": {
        "content": (
            "Les pronoms personnels remplacent un nom pour eviter sa repetition dans une phrase. "
            "Ils designent celui qui parle (je, nous), celui qui ecoute (tu, vous), "
            "ou ceux dont on parle (il, elle, ils, elles). "
            "Par exemple, dans la phrase 'Marie mange une pomme', "
            "on peut remplacer 'Marie' par 'elle' pour dire 'Elle mange une pomme'."
        ),
        "exercises": [
            {
                "type": "QCM",
                "question": "Quel pronom personnel remplace 'Marie' ?",
                "options": ["Elle", "Il", "Tu"],
                "answer": "Elle",
            },
            {"type": "open", "question": "Donne un exemple de phrase avec 'nous'.", "answer": "nous"},
            {"type": "activity", "question": "Remplace 'Pierre et Paul' par un pronom personnel.", "answer": "ils"},
            {
                "type": "QCM",
                "question": "Quel pronom personnel remplace 'nous' ?",
                "options": ["Ils", "Nous", "Vous"],
                "answer": "Nous",
            },
            {"type": "open", "question": "Ecris une phrase avec 'tu'.", "answer": "tu"},
            {"type": "activity", "question": "Remplace 'l'ecole' par un pronom personnel.", "answer": "elle"},
            {
                "type": "QCM",
                "question": "Quel pronom personnel remplace 'les enfants' ?",
                "options": ["Ils", "Elle", "Tu"],
                "answer": "Ils",
            },
            {"type": "open", "question": "Cite une phrase avec 'vous'.", "answer": "vous"},
            {
                "type": "QCM",
                "question": "Quel pronom personnel remplace 'la table' ?",
                "options": ["Elle", "Il", "Ils"],
                "answer": "Elle",
            },
            {
                "type": "activity",
                "question": "Transforme la phrase 'Les chiens jouent dans le jardin' en utilisant un pronom.",
                "answer": "Ils jouent dans le jardin.",
            },
        ],
    },
}


def _lesson_svg(title):
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#ecfeff'/>"
        "<rect x='22' y='22' width='276' height='136' rx='12' fill='#bfdbfe'/>"
        "<rect x='36' y='42' width='248' height='24' rx='6' fill='#fde68a'/>"
        "<rect x='36' y='78' width='120' height='18' rx='6' fill='#bbf7d0'/>"
        "<rect x='164' y='78' width='120' height='18' rx='6' fill='#bbf7d0'/>"
        "<rect x='36' y='106' width='248' height='32' rx='8' fill='#ddd6fe'/>"
        f"<text x='44' y='58' font-size='11' fill='#0f172a'>{title[:30]}</text>"
        "</svg>"
    )


def _exercise_svg(kind):
    color = "#bfdbfe"
    if kind == "qcm":
        color = "#bfdbfe"
    elif kind == "open":
        color = "#bbf7d0"
    elif kind == "comprehension":
        color = "#fde68a"
    elif kind == "application":
        color = "#fecaca"
    elif kind == "conjugaison":
        color = "#ddd6fe"
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 220 120'>"
        "<rect width='220' height='120' fill='#f8fafc'/>"
        f"<rect x='14' y='14' width='192' height='92' rx='10' fill='{color}'/>"
        "<line x1='24' y1='42' x2='196' y2='42' stroke='#334155' stroke-width='2'/>"
        "<line x1='24' y1='66' x2='160' y2='66' stroke='#334155' stroke-width='2'/>"
        "</svg>"
    )


def _lesson_content(title, summary, keywords):
    k1, k2, k3 = keywords
    return "\n".join(
        [
            f"<h2 style='color:#0f766e'>{title}</h2>",
            f"<p>Cette lecon de grammaire CM2 explique clairement: {title}.</p>",
            "<p>Une notion de grammaire aide a mieux lire, mieux ecrire et mieux comprendre les phrases.</p>",
            f"<p>Definition simple: {summary}</p>",
            f"<p>Mot cle 1: {k1}.</p>",
            f"<p>Mot cle 2: {k2}.</p>",
            f"<p>Mot cle 3: {k3}.</p>",
            "<p>Etape 1: lire attentivement la phrase complete.</p>",
            "<p>Etape 2: identifier la fonction grammaticale de chaque mot important.</p>",
            "<p>Etape 3: appliquer la regle de la lecon sans oublier la ponctuation.</p>",
            "<p>Etape 4: reformuler avec ses propres mots pour verifier la comprehension.</p>",
            "<p>Etape 5: relire la phrase corrigee et verifier si le sens reste logique.</p>",
            "<p>Erreur frequente: repondre trop vite sans analyser le sujet et le verbe.</p>",
            "<p>Astuce: souligner les indices grammaticaux avant de choisir une reponse.</p>",
            "<p>Application: utiliser la notion dans une phrase de la vie quotidienne.</p>",
            "<p>Resume: observer, comprendre, appliquer, corriger.</p>",
            _lesson_svg(title),
        ]
    )


def _expanded_program_content(title, raw_text, keywords):
    k1, k2, k3 = keywords
    return "\n".join(
        [
            f"<h2 style='color:#0f766e'>{title}</h2>",
            f"<p>{raw_text}</p>",
            "<p>Explication detaillee 1: on observe plusieurs phrases avant de repondre.</p>",
            "<p>Explication detaillee 2: on identifie les indices grammaticaux utiles.</p>",
            f"<p>Explication detaillee 3: le mot-cle principal est '{k1}'.</p>",
            f"<p>Explication detaillee 4: la notion secondaire importante est '{k2}'.</p>",
            f"<p>Explication detaillee 5: on retient aussi '{k3}'.</p>",
            "<p>Explication detaillee 6: on applique la regle dans des phrases de la vie quotidienne.</p>",
            "<p>Explication detaillee 7: on relit pour verifier le sens et la correction.</p>",
            "<p>Explication detaillee 8: on corrige les erreurs frequentes calmement.</p>",
            "<p>Explication detaillee 9: on peut comparer deux phrases pour mieux comprendre.</p>",
            "<p>Explication detaillee 10: on memorise un exemple modele.</p>",
            "<p>Explication detaillee 11: on entraine oral et ecrit ensemble.</p>",
            "<p>Resume: je lis, je comprends, j applique, je corrige.</p>",
            _lesson_svg(title),
        ]
    )


def _qcm(question, options, answer):
    return {
        "type": Exercise.TYPE_QCM,
        "interaction_type": Exercise.TYPE_QCM,
        "question": question,
        "choices_json": options,
        "correct_answer": answer,
        "media_json": [{"kind": "qcm", "inline_svg": _exercise_svg("qcm")}],
    }


def _open(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_OPEN,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
        "media_json": [{"kind": "open", "inline_svg": _exercise_svg("open")}],
    }


def _comprehension(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_COMPREHENSION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
        "media_json": [{"kind": "comprehension", "inline_svg": _exercise_svg("comprehension")}],
    }


def _application(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_APPLICATION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
        "media_json": [{"kind": "application", "inline_svg": _exercise_svg("application")}],
    }


def _conjugation(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_APPLICATION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
        "media_json": [{"kind": "conjugaison", "inline_svg": _exercise_svg("conjugaison")}],
    }


def _from_program_exercise(item):
    ex_type = str(item.get("type", "")).strip().lower()
    question = item.get("question", "")
    answer = item.get("answer", "reponse pertinente")
    if ex_type == "qcm":
        return _qcm(question, item.get("options", []), answer)
    if ex_type == "open":
        return _open(question, answer)
    if ex_type == "activity":
        return _application(question, answer)
    return _comprehension(question, answer)


def _exercises_for_lesson(title, keywords):
    override = PROGRAM_OVERRIDES.get(title)
    if override:
        rows = [_from_program_exercise(item) for item in override.get("exercises", [])]
        return rows[:10]

    k1, k2, k3 = keywords
    return [
        _qcm(
            f"QCM: Quel enonce respecte mieux la lecon '{title}' ?",
            [
                f"Je repere {k1} avant de repondre.",
                "Je reponds sans lire la phrase.",
                "Je supprime tous les mots difficiles.",
            ],
            f"Je repere {k1} avant de repondre.",
        ),
        _open(
            f"Question ouverte: Explique avec tes mots la notion '{title}'.",
            k1,
        ),
        _comprehension(
            "Question de comprehension: Pourquoi faut-il relire la phrase a la fin ?",
            "relire",
        ),
        _application(
            "Activite d application: Ecris une phrase correcte qui applique la regle.",
            k2,
        ),
        _conjugation(
            "Activite de conjugaison: Mets le verbe 'chanter' au present avec 'nous'.",
            "nous chantons",
        ),
        _qcm(
            "QCM: Quelle est une bonne strategie de travail ?",
            [
                "Observer les indices grammaticaux.",
                "Choisir au hasard.",
                "Ignorer la ponctuation.",
            ],
            "Observer les indices grammaticaux.",
        ),
        _open(
            "Question ouverte: Donne un exemple personnel en rapport avec la lecon.",
            k3,
        ),
        _comprehension(
            f"Question de comprehension: Le mot cle central est plutot '{k2}' ou 'football' ?",
            k2,
        ),
        _application(
            "Activite d application: Corrige cette phrase pour la rendre grammaticale.",
            "corrigee",
        ),
        _conjugation(
            "Activite de conjugaison: Mets 'finir' au present avec 'ils'.",
            "ils finissent",
        ),
    ]


class Command(BaseCommand):
    help = "Remplace CM2 > Grammaire par un programme complet avec lecons detaillees et 10 exercices interactifs."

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

        subject = Subject.objects.filter(level=level, name__iexact="Grammaire").order_by("id").first()
        if subject is None:
            subject = Subject.objects.create(level=level, name="Grammaire")

        old_lessons = Lesson.objects.filter(subject=subject)
        Exercise.objects.filter(lesson__in=old_lessons).delete()
        old_lessons.delete()

        lessons_created = 0
        exercises_created = 0

        for lesson_data in LESSONS:
            override = PROGRAM_OVERRIDES.get(lesson_data["title"])
            content_html = (
                _expanded_program_content(
                    lesson_data["title"],
                    override.get("content", lesson_data["summary"]),
                    lesson_data["keywords"],
                )
                if override
                else _lesson_content(
                    lesson_data["title"],
                    lesson_data["summary"],
                    lesson_data["keywords"],
                )
            )
            lesson = Lesson.objects.create(
                title=lesson_data["title"],
                description=lesson_data["summary"],
                content=content_html,
                visual_assets_json=[
                    {
                        "kind": "illustration",
                        "title": f"Illustration - {lesson_data['title']}",
                        "caption": "Observe le visuel avant de commencer les exercices.",
                        "inline_svg": _lesson_svg(lesson_data["title"]),
                    },
                    {
                        "kind": "schema",
                        "title": "Schema de grammaire",
                        "caption": "Repere les indices grammaticaux dans la phrase.",
                        "inline_svg": _exercise_svg("comprehension"),
                    },
                ],
                subject=subject,
            )
            lessons_created += 1

            rows = []
            for idx, ex in enumerate(_exercises_for_lesson(lesson_data["title"], lesson_data["keywords"]), start=1):
                difficulty = 1 if idx <= 3 else (2 if idx <= 7 else 3)
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=ex["type"],
                        interaction_type=ex["interaction_type"],
                        question=ex["question"],
                        choices_json=ex["choices_json"],
                        media_json=ex["media_json"],
                        correct_answer=ex["correct_answer"],
                        difficulty=difficulty,
                        curriculum_tag=f"{CURRICULUM_PREFIX}_{lesson_data['theme']}_Q{idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        self.stdout.write(self.style.SUCCESS("CM2 > Grammaire mise a jour"))
        self.stdout.write(f"Lecons creees: {lessons_created}")
        self.stdout.write(f"Exercices crees: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
