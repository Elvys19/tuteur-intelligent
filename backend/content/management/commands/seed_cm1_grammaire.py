from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CM1_GRAMMAIRE"


LESSONS = [
    {
        "theme": "PHRASE_PONCTUATION",
        "title": "La phrase et les signes de ponctuation",
        "summary": "Une phrase commence par une majuscule et se termine par un signe de ponctuation.",
        "keywords": ["phrase", "majuscule", "ponctuation"],
    },
    {
        "theme": "SIGNES_PONCTUATION",
        "title": "Les signes de ponctuation",
        "summary": "Le point, la virgule, le point d interrogation et le point d exclamation donnent le bon sens a la phrase.",
        "keywords": ["point", "virgule", "interrogation"],
    },
    {
        "theme": "COMPLEMENTS_CIRCONSTANCIELS",
        "title": "Les complements circonstanciels de lieu, de temps et de maniere",
        "summary": "Le complement circonstanciel indique ou, quand et comment se passe l action.",
        "keywords": ["lieu", "temps", "maniere"],
    },
    {
        "theme": "PRONOMS_PERSONNELS",
        "title": "La definition des pronoms personnels",
        "summary": "Les pronoms personnels remplacent un nom pour eviter les repetitions.",
        "keywords": ["pronoms", "personnels", "remplacer"],
    },
    {
        "theme": "PRONOMS_POSSESSIFS",
        "title": "Les pronoms possessifs",
        "summary": "Les pronoms possessifs montrent a qui appartient un objet ou une idee.",
        "keywords": ["possessifs", "appartenance", "mien"],
    },
    {
        "theme": "PRONOMS_DEMONSTRATIFS",
        "title": "Les pronoms demonstratifs",
        "summary": "Les pronoms demonstratifs designent une personne ou une chose deja connue.",
        "keywords": ["demonstratifs", "celui", "ceux"],
    },
    {
        "theme": "CONJ_SUBORDINATION",
        "title": "Les conjonctions de subordination",
        "summary": "Une conjonction de subordination relie une proposition principale a une proposition subordonnee.",
        "keywords": ["subordination", "parce que", "quand"],
    },
    {
        "theme": "MOTS_INVARIABLES",
        "title": "Les mots invariables",
        "summary": "Un mot invariable ne change pas en genre ni en nombre.",
        "keywords": ["invariables", "toujours", "forme"],
    },
    {
        "theme": "PREPOSITIONS",
        "title": "Les prepositions : notion",
        "summary": "La preposition introduit un complement et precise un lien dans la phrase.",
        "keywords": ["prepositions", "a", "dans"],
    },
    {
        "theme": "CONJ_COORDINATION",
        "title": "Les conjonctions de coordination (notion)",
        "summary": "Les conjonctions de coordination relient des mots ou des groupes de meme nature.",
        "keywords": ["coordination", "mais", "et"],
    },
    {
        "theme": "PRONOMS_RELATIFS",
        "title": "Les pronoms relatifs simples",
        "summary": "Les pronoms relatifs simples relient deux propositions sans repeter le nom.",
        "keywords": ["relatifs", "qui", "que"],
    },
]


def qcm(question, choices, answer):
    return {
        "type": Exercise.TYPE_QCM,
        "interaction_type": Exercise.TYPE_QCM,
        "question": question,
        "choices_json": choices,
        "correct_answer": answer,
        "media_json": None,
    }


def open_question(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_OPEN,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
        "media_json": None,
    }


def drawing(question):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_DRAWING,
        "question": question,
        "choices_json": None,
        "correct_answer": "dessin realise",
        "media_json": None,
    }


def comprehension(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_COMPREHENSION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
        "media_json": None,
    }


def application(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_APPLICATION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
        "media_json": None,
    }


def build_lesson_content(title, summary, keywords):
    key_a, key_b, key_c = keywords
    lines = [
        f"<h2 style='color:#0f766e'>{title}</h2>",
        f"<p>Cette lecon de grammaire CM1 explique la notion: {title}.</p>",
        f"<p>Objectif 1: identifier les elements importants lies a {key_a}.</p>",
        f"<p>Objectif 2: comprendre les regles essentielles sur {key_b}.</p>",
        f"<p>Objectif 3: appliquer la notion dans des phrases courtes et claires.</p>",
        "<p>On commence par observer des exemples simples de la vie scolaire.</p>",
        "<p>Ensuite, on repere les indices qui permettent de choisir la bonne reponse.</p>",
        "<p>Puis, on reformule la regle avec ses propres mots.</p>",
        f"<p>La notion principale est: {summary}</p>",
        f"<p>Mot cle 1: {key_a}.</p>",
        f"<p>Mot cle 2: {key_b}.</p>",
        f"<p>Mot cle 3: {key_c}.</p>",
        "<p>Attention aux erreurs frequentes: lire trop vite et oublier la consigne.</p>",
        "<p>Astuce: verifier la phrase complete avant de valider sa reponse.</p>",
        "<p>Mini rappel: une bonne reponse est une reponse justifiee.</p>",
        "<p>Resume: je lis, je comprends, j applique, puis je corrige.</p>",
        (
            "<svg width='320' height='190' viewBox='0 0 320 190' xmlns='http://www.w3.org/2000/svg' "
            "style='background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:6px;'>"
            "<rect x='18' y='18' width='284' height='154' rx='12' fill='#dbeafe'/>"
            "<rect x='36' y='40' width='248' height='26' rx='8' fill='#bfdbfe'/>"
            "<rect x='36' y='80' width='160' height='18' rx='6' fill='#fde68a'/>"
            "<rect x='36' y='110' width='210' height='18' rx='6' fill='#bbf7d0'/>"
            "<text x='46' y='57' font-size='12' fill='#0f172a'>Schema grammatical simplifie</text>"
            "<text x='46' y='94' font-size='11' fill='#0f172a'>Exemple de phrase</text>"
            "<text x='46' y='124' font-size='11' fill='#0f172a'>Analyse et correction</text>"
            "</svg>"
        ),
    ]
    return "\n".join(lines)


def build_visual_assets(title):
    return [
        {
            "kind": "illustration",
            "title": f"Illustration - {title}",
            "caption": "Observe le schema puis explique ce que tu vois.",
            "inline_svg": (
                "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
                "<rect width='320' height='180' fill='#ecfeff'/>"
                "<rect x='24' y='24' width='272' height='132' rx='12' fill='#bfdbfe'/>"
                "<text x='36' y='90' font-size='14' fill='#0f172a'>Lecon CM1 Grammaire</text>"
                "</svg>"
            ),
        },
        {
            "kind": "map",
            "title": "Carte mentale de la notion",
            "caption": "Relie chaque idee a la regle grammaticale.",
            "inline_svg": (
                "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
                "<rect width='320' height='180' fill='#f8fafc'/>"
                "<circle cx='160' cy='90' r='24' fill='#f97316'/>"
                "<line x1='160' y1='66' x2='100' y2='34' stroke='#334155' stroke-width='3'/>"
                "<line x1='160' y1='66' x2='220' y2='34' stroke='#334155' stroke-width='3'/>"
                "<line x1='160' y1='114' x2='100' y2='146' stroke='#334155' stroke-width='3'/>"
                "<line x1='160' y1='114' x2='220' y2='146' stroke='#334155' stroke-width='3'/>"
                "<rect x='74' y='22' width='52' height='20' rx='6' fill='#bfdbfe'/>"
                "<rect x='194' y='22' width='52' height='20' rx='6' fill='#bfdbfe'/>"
                "<rect x='74' y='138' width='52' height='20' rx='6' fill='#bbf7d0'/>"
                "<rect x='194' y='138' width='52' height='20' rx='6' fill='#bbf7d0'/>"
                "</svg>"
            ),
        },
    ]


def build_exercises(title, keywords):
    key_a, key_b, key_c = keywords
    return [
        qcm(
            f"QCM: Quelle proposition correspond le mieux a la lecon '{title}' ?",
            [
                f"Je repere {key_a} puis je justifie ma reponse.",
                "Je choisis au hasard sans lire la phrase.",
                "Je ne regarde pas la ponctuation.",
            ],
            f"Je repere {key_a} puis je justifie ma reponse.",
        ),
        open_question(
            f"Question ouverte: Explique avec tes mots la notion '{title}'.",
            key_a,
        ),
        drawing(
            f"Activite de dessin: Dessine un schema simple pour representer '{title}' (boites, fleches, mots)."
        ),
        comprehension(
            f"Question de comprehension: Pourquoi la notion '{title}' est-elle utile pour mieux ecrire ?",
            key_b,
        ),
        application(
            f"Activite d application: Ecris une phrase correcte qui montre '{title}'.",
            key_c,
        ),
        qcm(
            f"QCM: Dans une phrase CM1, quel indice t aide d abord pour '{title}' ?",
            [
                f"L indice lie a {key_b}.",
                "La couleur du cahier.",
                "Le nombre de pages du livre.",
            ],
            f"L indice lie a {key_b}.",
        ),
        open_question(
            "Question ouverte: Cite une erreur frequente et propose une correction.",
            "erreur",
        ),
        comprehension(
            "Question de comprehension: Quelle etape fais-tu avant de valider une reponse ?",
            "verifier",
        ),
        application(
            "Activite d application: Transforme une phrase simple en phrase plus correcte selon la regle.",
            "phrase",
        ),
        drawing(
            "Activite de dessin: Fais une carte mentale (centre + 3 branches) de la lecon."
        ),
    ]


class Command(BaseCommand):
    help = "Cree ou remplace CM1 > Grammaire avec 11 lecons et 10 exercices interactifs par lecon."

    @transaction.atomic
    def handle(self, *args, **options):
        level = Level.objects.filter(name__iexact="CM1").order_by("id").first()
        if level is None:
            level = Level.objects.create(name="CM1", order=5, category="PRIMARY")
        else:
            updates = []
            if level.name != "CM1":
                level.name = "CM1"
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
            title = lesson_data["title"]
            summary = lesson_data["summary"]
            keywords = lesson_data["keywords"]

            lesson = Lesson.objects.create(
                title=title,
                description=summary,
                content=build_lesson_content(title, summary, keywords),
                visual_assets_json=build_visual_assets(title),
                subject=subject,
            )
            lessons_created += 1

            rows = []
            for idx, ex in enumerate(build_exercises(title, keywords), start=1):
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

        self.stdout.write(self.style.SUCCESS("CM1 > Grammaire mis a jour"))
        self.stdout.write(f"Lecons creees: {lessons_created}")
        self.stdout.write(f"Exercices crees: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
