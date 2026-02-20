from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_TAG = "BF_CE2_SCIENCES_OBSERVATION"


def short(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


LESSONS = [
    {
        "title": "Le vent",
        "content": """
<h2 style="color:#0f766e">Le vent</h2>
<p>Le vent est de l’air en mouvement. On ne voit pas le vent mais on voit ses effets sur les arbres, la poussière ou les drapeaux. Le vent peut être faible ou fort. Il aide à sécher les vêtements et peut produire de l’électricité avec les éoliennes. Parfois il devient dangereux quand il souffle très fort.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>Le vent est de l’air qui bouge.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Arbres qui bougent, drapeau qui flotte.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
On ne voit pas le vent, on voit ses effets.
</div>
""".strip(),
        "exercises": [
            short("Le vent est quoi ?", "air en mouvement"),
            short("On voit le vent ?", "non"),
            short("Le vent peut être faible ou…", "fort"),
            short("Exemple effet du vent", "arbres bougent"),
            short("Objet qui tourne avec vent", "éolienne"),
            short("Vrai/Faux : le vent est solide", "faux"),
            short("Le vent peut sécher quoi ?", "vêtements"),
            short("Complète : vent = air en ______", "mouvement"),
            short("Vent fort est-il dangereux ?", "oui"),
            short("Cite une chose que le vent bouge", "drapeau"),
        ],
    },
    {
        "title": "Les organes de la digestion",
        "content": """
<h2 style="color:#0f766e">Les organes de la digestion</h2>
<p>La digestion est le processus qui transforme les aliments en nutriments pour le corps. Les principaux organes sont la bouche, l’œsophage, l’estomac et les intestins. La bouche mâche les aliments. L’estomac les transforme. Les intestins absorbent les nutriments. Une bonne digestion aide à rester en bonne santé.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>La digestion transforme les aliments pour nourrir le corps.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Bouche, estomac, intestin.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Mâcher, transformer, absorber.
</div>
""".strip(),
        "exercises": [
            short("La digestion sert à quoi ?", "transformer aliments"),
            short("Premier organe ?", "bouche"),
            short("Organe qui absorbe nutriments", "intestin"),
            short("L’estomac fait quoi ?", "transforme"),
            short("Vrai/Faux digestion commence dans l’estomac", "faux"),
            short("Mâcher se fait où ?", "bouche"),
            short("Organe tube long", "intestin"),
            short("Complète : digestion = transformation des ______", "aliments"),
            short("Sans digestion on vit ?", "non"),
            short("Cite un organe digestif", "estomac"),
        ],
    },
    {
        "title": "Le lait",
        "content": """
<h2 style="color:#0f766e">Le lait</h2>
<p>Le lait est un aliment très nutritif. Il contient du calcium qui rend les os solides. Il vient des animaux comme la vache ou la chèvre. Le lait peut être transformé en fromage ou en yaourt. Les enfants doivent boire du lait pour bien grandir.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>Le lait aide à grandir et à renforcer les os.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Lait de vache, lait de chèvre.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Le calcium du lait rend les os solides.
</div>
""".strip(),
        "exercises": [
            short("Le lait rend quoi solide ?", "os"),
            short("Il vient de quel animal ?", "vache"),
            short("Produit du lait", "fromage"),
            short("Le lait est nutritif ?", "oui"),
            short("Vrai/Faux lait vient des plantes", "faux"),
            short("Le lait aide à", "grandir"),
            short("Couleur du lait", "blanc"),
            short("Animal autre que vache", "chèvre"),
            short("Le lait est liquide ou solide ?", "liquide"),
            short("Calcium sert à", "os"),
        ],
    },
    {
        "title": "La viande",
        "content": """
<h2 style="color:#0f766e">La viande</h2>
<p>La viande est un aliment riche en protéines. Elle aide à construire les muscles. Elle vient des animaux comme le poulet, la vache ou la chèvre. Il faut bien la cuire pour éviter les maladies. Une alimentation équilibrée comprend un peu de viande.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>La viande nourrit le corps, mais il faut la cuire correctement.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Poulet, bœuf, chèvre.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
La viande apporte des protéines pour les muscles.
</div>
""".strip(),
        "exercises": [
            short("La viande contient quoi ?", "protéines"),
            short("Elle aide à construire quoi ?", "muscles"),
            short("Exemple animal", "poulet"),
            short("Il faut cuire viande ?", "oui"),
            short("Vrai/Faux viande vient des plantes", "faux"),
            short("Trop manger viande est bon ?", "non"),
            short("La viande crue est-elle dangereuse ?", "oui"),
            short("Complète viande aide les ______", "muscles"),
            short("La viande est aliment", "nutritif"),
            short("Cite une viande", "bœuf"),
        ],
    },
    {
        "title": "L’eau et les boissons alcoolisées",
        "content": """
<h2 style="color:#0f766e">L’eau et les boissons alcoolisées</h2>
<p>L’eau est indispensable à la vie. Elle hydrate le corps et aide les organes à fonctionner. Les enfants doivent boire beaucoup d’eau chaque jour. Les boissons alcoolisées sont dangereuses pour les enfants. Elles peuvent nuire à la santé et au cerveau. Il faut éviter l’alcool.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>L’eau est saine ; l’alcool est dangereux pour les enfants.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Boire de l’eau propre tous les jours.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Pour rester en bonne santé, choisir l’eau.
</div>
""".strip(),
        "exercises": [
            short("L’eau est-elle importante ?", "oui"),
            short("Elle hydrate quoi ?", "corps"),
            short("Les enfants doivent boire quoi ?", "eau"),
            short("L’alcool est bon pour enfant ?", "non"),
            short("Vrai/Faux alcool est sans danger", "faux"),
            short("L’eau aide les", "organes"),
            short("Boisson la plus saine", "eau"),
            short("Complète eau = source de ______", "vie"),
            short("Trop alcool fait quoi ?", "malade"),
            short("On doit éviter", "alcool"),
        ],
    },
    {
        "title": "La poule",
        "content": """
<h2 style="color:#0f766e">La poule</h2>
<p>La poule est un animal domestique. Elle pond des œufs que les humains mangent. Elle se nourrit de graines et d’insectes. Elle vit dans un poulailler. La poule protège ses poussins. Elle est utile pour l’alimentation.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>La poule est un animal domestique utile.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Œufs, poussins, poulailler.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
La poule nourrit et protège ses petits.
</div>
""".strip(),
        "exercises": [
            short("La poule pond quoi ?", "œufs"),
            short("Elle mange quoi ?", "graines"),
            short("Elle vit où ?", "poulailler"),
            short("Petit de la poule", "poussin"),
            short("Vrai/Faux poule est sauvage", "faux"),
            short("La poule est utile ?", "oui"),
            short("Elle protège qui ?", "poussins"),
            short("La poule est animal", "domestique"),
            short("Elle vole bien ?", "non"),
            short("Produit principal", "œuf"),
        ],
    },
    {
        "title": "La pintade",
        "content": """
<h2 style="color:#0f766e">La pintade</h2>
<p>La pintade est un oiseau domestique proche de la poule. Elle a des plumes grises tachetées. Elle mange des insectes et des graines. Sa viande est consommée. Elle vit souvent dans les fermes. Elle peut courir très vite.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>La pintade est un oiseau domestique de la ferme.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Plumes grises tachetées, course rapide.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
La pintade ressemble à la poule.
</div>
""".strip(),
        "exercises": [
            short("La pintade est quel animal ?", "oiseau"),
            short("Couleur plumage", "gris tacheté"),
            short("Elle mange quoi ?", "insectes"),
            short("Elle vit où ?", "ferme"),
            short("Vrai/Faux pintade est poisson", "faux"),
            short("Elle court vite ?", "oui"),
            short("Elle est proche de ?", "poule"),
            short("Sa viande est mangée ?", "oui"),
            short("Elle pond des ?", "œufs"),
            short("Elle est domestique ?", "oui"),
        ],
    },
    {
        "title": "Les microbes et les maladies",
        "content": """
<h2 style="color:#0f766e">Les microbes et les maladies</h2>
<p>Les microbes sont de très petits êtres invisibles. Certains microbes causent des maladies. Ils se trouvent sur les mains sales ou dans l’eau sale. Pour éviter les maladies il faut se laver les mains, boire de l’eau propre et manger des aliments propres. L’hygiène protège la santé.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>Hygiène = protection contre les microbes.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Se laver les mains, boire de l’eau propre.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Les microbes sont invisibles mais dangereux.
</div>
""".strip(),
        "exercises": [
            short("Les microbes sont visibles ?", "non"),
            short("Ils causent quoi ?", "maladies"),
            short("Où vivent-ils ?", "mains sales"),
            short("Comment éviter microbes ?", "se laver mains"),
            short("Vrai/Faux eau sale est saine", "faux"),
            short("Les microbes sont", "petits"),
            short("L’hygiène protège", "santé"),
            short("Il faut boire eau", "propre"),
            short("Complète microbes causent des ______", "maladies"),
            short("Pour éviter microbes on doit", "laver mains"),
        ],
    },
    {
        "title": "Les parties de la plante",
        "content": """
<h2 style="color:#0f766e">Les parties de la plante</h2>
<p>Une plante est composée de plusieurs parties. Les racines absorbent l’eau du sol. La tige soutient la plante. Les feuilles fabriquent la nourriture grâce au soleil. Les fleurs donnent les fruits. Chaque partie a un rôle important.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>Chaque partie de la plante a une fonction.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Racine, tige, feuille, fleur.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Sans racines, la plante ne peut pas vivre.
</div>
""".strip(),
        "exercises": [
            short("Les racines prennent quoi ?", "eau"),
            short("La tige sert à", "soutenir"),
            short("Les feuilles fabriquent quoi ?", "nourriture"),
            short("Les fleurs donnent", "fruits"),
            short("Vrai/Faux feuilles sont sous terre", "faux"),
            short("Soleil aide qui ?", "feuilles"),
            short("Partie sous terre", "racine"),
            short("Partie qui porte feuilles", "tige"),
            short("La plante a combien parties principales", "plusieurs"),
            short("Sans racine plante vit ?", "non"),
        ],
    },
    {
        "title": "Fleur, fruit et graine",
        "content": """
<h2 style="color:#0f766e">Fleur, fruit et graine</h2>
<p>La fleur est la partie colorée de la plante. Après la fleur vient le fruit. Dans le fruit on trouve les graines. Les graines peuvent donner une nouvelle plante. Les fruits servent aussi de nourriture pour les humains et les animaux.</p>
<h3 style="color:#2563eb">✅ Règle</h3>
<p>Fleur → fruit → graine → nouvelle plante.</p>
<h3 style="color:#f97316">✅ Exemples</h3>
<p>Mangue et noyau, tomate et graines.</p>
<div style="background:#eff6ff;border:1px solid #93c5fd;padding:10px;border-radius:12px">
<strong style="color:#2563eb">📌 Rappel CE2</strong><br/>
Les graines servent à reproduire la plante.
</div>
""".strip(),
        "exercises": [
            short("La fleur devient quoi ?", "fruit"),
            short("Le fruit contient", "graines"),
            short("Les graines donnent", "plante"),
            short("Fruit sert à", "manger"),
            short("Vrai/Faux graine est vivante", "vrai"),
            short("Partie colorée", "fleur"),
            short("Graine sert à", "reproduire plante"),
            short("Sans graine plante naît ?", "non"),
            short("Fruit protège", "graines"),
            short("Complète fleur → fruit → ______ → graine", "graine"),
        ],
    },
]


class Command(BaseCommand):
    help = "Remplace le contenu CE2 de Sciences d'observation."

    @transaction.atomic
    def handle(self, *args, **options):
        level = Level.objects.filter(name__iexact="CE2").order_by("id").first()
        if level is None:
            level = Level.objects.create(name="CE2", order=4, category="PRIMARY")

        subjects_qs = Subject.objects.filter(level=level).filter(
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
            for ex in lesson_data["exercises"]:
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=ex["type"],
                        question=ex["question"],
                        choices_json=ex["choices_json"],
                        correct_answer=ex["correct_answer"],
                        difficulty=2,
                        curriculum_tag=CURRICULUM_TAG,
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            exercises_created += len(rows)

        self.stdout.write("✔ Sciences CE2 mises à jour")
        self.stdout.write(f"✔ {lessons_created} leçons ajoutées")
        self.stdout.write(f"✔ {exercises_created} exercices ajoutés")
