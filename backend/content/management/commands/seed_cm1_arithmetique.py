from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CM1_ARITHMETIQUE"


LESSONS = [
    {
        "theme": "ADDITION_ENTIERS",
        "title": "L addition des nombres entiers",
        "summary": "Pour additionner des nombres entiers, on aligne les chiffres par colonnes et on gere les retenues.",
        "keywords": ["addition", "entiers", "retenue"],
        "mental_op": ("58 + 27", "85"),
        "app_example": "Dans une classe, 18 eleves + 16 eleves participent a un jeu. Combien au total ?",
        "app_answer": "34",
    },
    {
        "theme": "DECIMAUX_GENERALITES",
        "title": "Les nombres decimaux : generalites",
        "summary": "Un nombre decimal comporte une partie entiere, une virgule et une partie decimale.",
        "keywords": ["decimaux", "virgule", "partie"],
        "mental_op": ("3,4 + 0,5", "3,9"),
        "app_example": "Une bouteille contient 1,5 L puis on ajoute 0,5 L. Quelle quantite totale ?",
        "app_answer": "2,0",
    },
    {
        "theme": "ADDITION_DECIMAUX",
        "title": "L addition des nombres decimaux",
        "summary": "Pour additionner des decimaux, on aligne les virgules puis on additionne chaque colonne.",
        "keywords": ["addition", "decimaux", "virgules"],
        "mental_op": ("2,8 + 1,2", "4,0"),
        "app_example": "Tu achetes 2,75 kg de riz et 1,25 kg de maïs. Quelle masse totale ?",
        "app_answer": "4,00",
    },
    {
        "theme": "SOUSTRACTION_ENTIERS_DECIMAUX",
        "title": "La soustraction des nombres entiers et des nombres decimaux",
        "summary": "La soustraction consiste a retirer une quantite d une autre en respectant l alignement des colonnes.",
        "keywords": ["soustraction", "difference", "alignement"],
        "mental_op": ("92 - 38", "54"),
        "app_example": "Un trajet fait 12,5 km. Tu as deja marche 4,2 km. Combien reste-t-il ?",
        "app_answer": "8,3",
    },
    {
        "theme": "MULTIPLICATION_PREUVE",
        "title": "Les nombres entiers : multiplication et preuve",
        "summary": "La multiplication repete une addition et la preuve verifie le resultat par une operation inverse.",
        "keywords": ["multiplication", "preuve", "verification"],
        "mental_op": ("7 x 8", "56"),
        "app_example": "Un paquet contient 24 craies. Combien de craies dans 5 paquets ?",
        "app_answer": "120",
    },
    {
        "theme": "GAINS_DEPENSES_ECONOMIES",
        "title": "Les gains, les depenses et les economies",
        "summary": "Le gain est l argent recu, la depense est l argent utilise et l economie est ce qu on garde.",
        "keywords": ["gains", "depenses", "economies"],
        "mental_op": ("1000 - 350", "650"),
        "app_example": "Tu reçois 3000 F, tu dépenses 1800 F. Quelle economie reste ?",
        "app_answer": "1200",
    },
    {
        "theme": "PRIX_REVIENT_VENTE_PERTE",
        "title": "Prix de revient - Prix de vente - Perte",
        "summary": "Il y a perte quand le prix de vente est inferieur au prix de revient.",
        "keywords": ["prix de revient", "prix de vente", "perte"],
        "mental_op": ("2500 - 2100", "400"),
        "app_example": "Un objet coute 4500 F a produire et est vendu 4000 F. Quelle perte ?",
        "app_answer": "500",
    },
    {
        "theme": "PRIX_VENTE_BENEFICE",
        "title": "Prix de vente - Benefice",
        "summary": "Le benefice est la difference positive entre le prix de vente et le prix de revient.",
        "keywords": ["prix de vente", "benefice", "difference"],
        "mental_op": ("5200 - 4300", "900"),
        "app_example": "Prix de revient 3000 F, prix de vente 3800 F. Quel benefice ?",
        "app_answer": "800",
    },
    {
        "theme": "FRACTIONS_GENERALITES",
        "title": "Les fractions : generalites",
        "summary": "Une fraction represente une ou plusieurs parts d un tout partage en parts egales.",
        "keywords": ["fractions", "numerateur", "denominateur"],
        "mental_op": ("1/2 de 10", "5"),
        "app_example": "Une tarte est partagee en 8 parts egales. Tu manges 3 parts. Quelle fraction ?",
        "app_answer": "3/8",
    },
    {
        "theme": "ECRITURE_DECIMALE_FRACTIONS",
        "title": "L ecriture decimale des fractions ordinaires",
        "summary": "Certaines fractions peuvent s ecrire en nombre decimal en effectuant une division.",
        "keywords": ["ecriture decimale", "fractions", "division"],
        "mental_op": ("1/4 en decimal", "0,25"),
        "app_example": "Convertis 3/10 en ecriture decimale.",
        "app_answer": "0,3",
    },
    {
        "theme": "COMPARAISON_FRACTIONS",
        "title": "La comparaison des fractions",
        "summary": "On compare des fractions avec meme denominateur, meme numerateur ou en les convertissant.",
        "keywords": ["comparaison", "fractions", "ordre"],
        "mental_op": ("Comparer 1/2 et 1/3", "1/2"),
        "app_example": "Entre 5/8 et 3/8, laquelle est la plus grande ?",
        "app_answer": "5/8",
    },
    {
        "theme": "NOMBRE_A_PARTIR_FRACTION",
        "title": "Les fractions : trouver un nombre a partir de sa fraction",
        "summary": "Pour trouver un nombre a partir d une fraction, on utilise la relation part et tout.",
        "keywords": ["fraction", "nombre", "part"],
        "mental_op": ("Si 1/5 = 4 alors le tout ?", "20"),
        "app_example": "Si 1/4 d une longueur vaut 6 cm, quelle est la longueur totale ?",
        "app_answer": "24",
    },
    {
        "theme": "POURCENTAGES",
        "title": "Les pourcentages",
        "summary": "Un pourcentage signifie une partie sur 100 et permet de representer des proportions.",
        "keywords": ["pourcentages", "sur 100", "proportion"],
        "mental_op": ("10% de 200", "20"),
        "app_example": "Une classe de 40 eleves a 25% de filles absentes. Combien de filles absentes ?",
        "app_answer": "10",
    },
    {
        "theme": "PARTAGES_INEGAUX",
        "title": "Les partages inegaux",
        "summary": "Un partage inegal distribue des quantites differentes selon une regle ou un besoin.",
        "keywords": ["partages", "inegaux", "repartition"],
        "mental_op": ("Partager 30 en 10 et 20", "10 et 20"),
        "app_example": "On partage 90 F en trois parts: 20 F, 30 F, et le reste. Quelle est la troisieme part ?",
        "app_answer": "40",
    },
    {
        "theme": "RESOLUTION_PROBLEME",
        "title": "La resolution de probleme",
        "summary": "Resoudre un probleme demande de lire, choisir la bonne operation, calculer puis verifier.",
        "keywords": ["probleme", "strategie", "verification"],
        "mental_op": ("45 + 37", "82"),
        "app_example": "Un marchand vend 15 cahiers le matin et 23 l apres-midi. Combien de cahiers au total ?",
        "app_answer": "38",
    },
]


def qcm(question, choices, answer):
    return {
        "type": Exercise.TYPE_QCM,
        "interaction_type": Exercise.TYPE_QCM,
        "question": question,
        "choices_json": choices,
        "correct_answer": answer,
    }


def open_question(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_OPEN,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


def mental_calc(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_APPLICATION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


def comprehension(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_COMPREHENSION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


def application(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": Exercise.INTERACTION_APPLICATION,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


def build_lesson_content(title, summary, keywords):
    k1, k2, k3 = keywords
    return "\n".join(
        [
            f"<h2 style='color:#0f766e'>{title}</h2>",
            f"<p>Cette lecon d arithmetique CM1 traite le theme: {title}.</p>",
            "<p>Objectif: comprendre la methode puis l appliquer avec des calculs progressifs.</p>",
            f"<p>Definition simple: {summary}</p>",
            f"<p>Mot cle 1: {k1}.</p>",
            f"<p>Mot cle 2: {k2}.</p>",
            f"<p>Mot cle 3: {k3}.</p>",
            "<p>Etape 1: lire l enonce et identifier les donnees numeriques importantes.</p>",
            "<p>Etape 2: choisir l operation adaptee (addition, soustraction, multiplication, division).</p>",
            "<p>Etape 3: poser le calcul proprement en alignant les chiffres ou les virgules.</p>",
            "<p>Etape 4: effectuer le calcul et noter le resultat avec son unite si besoin.</p>",
            "<p>Etape 5: verifier la coherence du resultat et corriger en cas d erreur.</p>",
            "<p>Erreur frequente: melanger les operations ou oublier une donnee du probleme.</p>",
            "<p>Astuce: faire un mini-schema ou un tableau avant de calculer.</p>",
            "<p>Application concrete: relier cette notion a des situations de vie courante.</p>",
            "<p>Resume: je lis, je choisis, je calcule, je verifie.</p>",
            (
                "<svg width='320' height='200' viewBox='0 0 320 200' xmlns='http://www.w3.org/2000/svg' "
                "style='background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:6px;'>"
                "<rect x='18' y='18' width='284' height='164' rx='10' fill='#dbeafe'/>"
                "<rect x='32' y='34' width='256' height='24' rx='6' fill='#bfdbfe'/>"
                "<rect x='32' y='70' width='80' height='24' rx='6' fill='#fde68a'/>"
                "<rect x='120' y='70' width='80' height='24' rx='6' fill='#fde68a'/>"
                "<rect x='208' y='70' width='80' height='24' rx='6' fill='#fde68a'/>"
                "<rect x='32' y='108' width='256' height='56' rx='8' fill='#bbf7d0'/>"
                "<text x='40' y='50' font-size='12' fill='#0f172a'>Schema mathematique simplifie</text>"
                "<text x='42' y='86' font-size='11' fill='#0f172a'>Donnees</text>"
                "<text x='130' y='86' font-size='11' fill='#0f172a'>Operation</text>"
                "<text x='218' y='86' font-size='11' fill='#0f172a'>Resultat</text>"
                "<text x='42' y='130' font-size='11' fill='#0f172a'>Verification et conclusion</text>"
                "</svg>"
            ),
        ]
    )


def build_visual_assets(title):
    return [
        {
            "kind": "illustration",
            "title": f"Illustration - {title}",
            "caption": "Observe le schema puis explique la methode de calcul.",
            "inline_svg": (
                "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
                "<rect width='320' height='180' fill='#ecfeff'/>"
                "<rect x='24' y='24' width='272' height='132' rx='12' fill='#bfdbfe'/>"
                "<text x='34' y='90' font-size='14' fill='#0f172a'>CM1 - Arithmetique</text>"
                "</svg>"
            ),
        },
        {
            "kind": "diagram",
            "title": "Diagramme de calcul",
            "caption": "Lis le diagramme pour relier donnees et operation.",
            "inline_svg": (
                "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
                "<rect width='320' height='180' fill='#f8fafc'/>"
                "<circle cx='80' cy='90' r='24' fill='#fde68a'/>"
                "<circle cx='160' cy='90' r='24' fill='#f97316'/>"
                "<circle cx='240' cy='90' r='24' fill='#22c55e'/>"
                "<line x1='104' y1='90' x2='136' y2='90' stroke='#334155' stroke-width='3'/>"
                "<line x1='184' y1='90' x2='216' y2='90' stroke='#334155' stroke-width='3'/>"
                "<text x='58' y='95' font-size='10' fill='#0f172a'>A</text>"
                "<text x='138' y='95' font-size='10' fill='#0f172a'>Op</text>"
                "<text x='218' y='95' font-size='10' fill='#0f172a'>R</text>"
                "</svg>"
            ),
        },
    ]


def build_exercises(lesson):
    op, op_answer = lesson["mental_op"]
    title = lesson["title"]
    summary = lesson["summary"]
    k1, k2, _ = lesson["keywords"]
    app_example = lesson["app_example"]
    app_answer = lesson["app_answer"]

    return [
        qcm(
            f"QCM: Quelle affirmation est correcte pour '{title}' ?",
            [
                f"Je comprends {k1} puis j applique la bonne operation.",
                "Je choisis une operation au hasard.",
                "Je ne verifie jamais mon resultat.",
            ],
            f"Je comprends {k1} puis j applique la bonne operation.",
        ),
        open_question(
            f"Question ouverte: Explique simplement cette notion: {summary}",
            k2,
        ),
        mental_calc(
            f"Calcul mental: Calcule rapidement {op}.",
            op_answer,
        ),
        comprehension(
            "Question de comprehension: Pourquoi faut-il verifier le resultat a la fin ?",
            "verifier",
        ),
        application(
            f"Activite d application: {app_example}",
            app_answer,
        ),
        qcm(
            "QCM: Quelle est la meilleure premiere etape ?",
            [
                "Lire l enonce et repere les donnees.",
                "Ecrire directement une reponse.",
                "Ignorer l unite.",
            ],
            "Lire l enonce et repere les donnees.",
        ),
        mental_calc(
            "Calcul mental: Double 35.",
            "70",
        ),
        comprehension(
            f"Question de comprehension: Dans cette lecon, quel mot est central: '{k1}' ou 'musique' ?",
            k1,
        ),
        application(
            "Activite d application: Ecris une mini phrase-reponse avec unite.",
            "unite",
        ),
        open_question(
            "Question ouverte: Donne une erreur frequente et propose une correction.",
            "erreur",
        ),
    ]


class Command(BaseCommand):
    help = "Cree ou remplace CM1 > Arithmetique avec 15 lecons et 10 exercices interactifs par lecon."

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

        subject = Subject.objects.filter(level=level, name__iexact="Arithmetique").order_by("id").first()
        if subject is None:
            subject = Subject.objects.create(level=level, name="Arithmetique")

        old_lessons = Lesson.objects.filter(subject=subject)
        Exercise.objects.filter(lesson__in=old_lessons).delete()
        old_lessons.delete()

        lessons_created = 0
        exercises_created = 0

        for lesson_data in LESSONS:
            lesson = Lesson.objects.create(
                title=lesson_data["title"],
                description=lesson_data["summary"],
                content=build_lesson_content(
                    lesson_data["title"],
                    lesson_data["summary"],
                    lesson_data["keywords"],
                ),
                visual_assets_json=build_visual_assets(lesson_data["title"]),
                subject=subject,
            )
            lessons_created += 1

            rows = []
            for idx, ex in enumerate(build_exercises(lesson_data), start=1):
                difficulty = 1 if idx <= 3 else (2 if idx <= 7 else 3)
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=ex["type"],
                        interaction_type=ex["interaction_type"],
                        question=ex["question"],
                        choices_json=ex["choices_json"],
                        media_json=None,
                        correct_answer=ex["correct_answer"],
                        difficulty=difficulty,
                        curriculum_tag=f"{CURRICULUM_PREFIX}_{lesson_data['theme']}_Q{idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        self.stdout.write(self.style.SUCCESS("CM1 > Arithmetique mis a jour"))
        self.stdout.write(f"Lecons creees: {lessons_created}")
        self.stdout.write(f"Exercices crees: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
