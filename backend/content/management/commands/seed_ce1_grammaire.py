from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CE1_GRAMMAIRE"


def short(question, answer):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
    }


LESSONS = [
    {
        "theme": "PHRASE_MOT",
        "title": "La phrase – le mot",
        "content": """
<h2 style="color:#0f766e">La phrase – le mot</h2>
<p>La phrase est un ensemble de mots qui exprime une pensée complète.</p>
<p>Une phrase commence par une majuscule et se termine par un point.</p>
<p>Une phrase se compose de groupes de mots appelés groupe nominal (le sujet) et groupe verbal (l'action).</p>
<p>Nous allons apprendre à analyser la structure d'une phrase et à comprendre son rôle.</p>
<p>Observer le sujet et l'action aide à mieux lire et écrire.</p>
""".strip(),
        "exercises": [
            short("Identifie les phrases et les groupes de mots dans une liste donnée.", "Réponse attendue selon la liste."),
            short("Complète les phrases manquantes avec un groupe nominal et un groupe verbal.", "Ajouter un sujet + un verbe."),
            short("Trouve le sujet et le verbe dans une phrase.", "Sujet + verbe correctement repérés."),
            short("Transforme une phrase affirmative en question.", "La phrase devient interrogative."),
            short("Change le sujet de la phrase.", "Nouveau sujet correct."),
            short("Indique si la phrase est complète ou non.", "Complète ou incomplète."),
            short("Identifie le groupe nominal et verbal dans des phrases simples.", "GN et GV correctement identifiés."),
            short("Réécris une phrase en ajoutant un adjectif.", "Phrase enrichie avec adjectif."),
            short("Associe les groupes de mots qui forment une phrase complète.", "Associations correctes."),
            short("Écris 5 phrases avec différents types de groupes nominaux.", "5 phrases correctes."),
        ],
    },
    {
        "theme": "NOM",
        "title": "Le nom",
        "content": """
<h2 style="color:#0f766e">Le nom</h2>
<p>Un nom est un mot qui sert à désigner une personne, un animal, un objet ou une idée.</p>
<p>Il peut être soit un nom commun, soit un nom propre.</p>
<p>Les noms communs désignent des éléments généraux comme "chat".</p>
<p>Les noms propres désignent des éléments spécifiques comme "Paris".</p>
<p>Reconnaître les noms aide à mieux comprendre les phrases.</p>
""".strip(),
        "exercises": [
            short("Identifie les noms communs et les noms propres dans une liste.", "Classement correct des noms."),
            short("Transforme un nom propre en nom commun et vice versa.", "Transformation correcte."),
            short("Complète des phrases avec des noms propres ou communs.", "Noms bien choisis."),
            short("Accorde les noms au pluriel.", "Pluriels corrects."),
            short("Complète des phrases en mettant les noms au pluriel.", "Pluriels bien formés."),
            short("Trouve des exemples de noms dans une phrase.", "Noms correctement trouvés."),
            short("Remplace un nom par un pronom.", "Pronom adapté."),
            short("Écris une phrase avec au moins trois noms différents.", "Phrase avec 3 noms ou plus."),
            short("Classe les noms en fonction de leur genre.", "Masculin / féminin correct."),
            short("Identifie les noms dans un texte court et précise s'ils sont communs ou propres.", "Analyse correcte des noms."),
        ],
    },
    {
        "theme": "VERBE",
        "title": "Le verbe",
        "content": """
<h2 style="color:#0f766e">Le verbe</h2>
<p>Le verbe est un mot qui exprime une action, un état ou un devenir.</p>
<p>Il se conjugue en fonction du temps et du sujet.</p>
<p>Par exemple, dans "Marie mange", "mange" est le verbe.</p>
<p>Le verbe est essentiel pour comprendre ce que fait le sujet.</p>
<p>Il est important de savoir reconnaître un verbe dans une phrase.</p>
""".strip(),
        "exercises": [
            short("Identifie le verbe dans différentes phrases.", "Verbes correctement identifiés."),
            short("Conjugue le verbe \"être\" au présent de l'indicatif.", "je suis, tu es, il est, nous sommes, vous êtes, ils sont"),
            short("Mets un verbe au passé composé dans une phrase.", "Phrase correcte au passé composé."),
            short("Transforme une phrase au présent en une phrase au futur.", "Phrase correcte au futur."),
            short("Conjugue des verbes réguliers au présent.", "Conjugaisons correctes."),
            short("Remplace un verbe par un synonyme.", "Synonyme adapté."),
            short("Écris une phrase en utilisant le verbe \"avoir\".", "Exemple: J'ai un livre."),
            short("Complète une phrase avec un verbe au passé.", "Verbe au passé correct."),
            short("Identifie le type de verbe (action, état) dans une phrase.", "Type correctement identifié."),
            short("Conjugue un verbe irrégulier au présent.", "Conjugaison correcte."),
        ],
    },
    {
        "theme": "MASCULIN_FEMININ",
        "title": "Le masculin et le féminin des noms",
        "content": """
<h2 style="color:#0f766e">Le masculin et le féminin des noms</h2>
<p>Les noms ont un genre, masculin ou féminin.</p>
<p>Certains noms changent complètement de forme.</p>
<p>D'autres gardent la même forme et ajoutent un suffixe pour marquer le féminin.</p>
<p>On peut souvent reconnaître le genre avec les déterminants (un, une, le, la).</p>
<p>Comprendre le genre aide à mieux accorder les mots dans la phrase.</p>
""".strip(),
        "exercises": [
            short("Transforme des noms masculins en féminins.", "Transformations correctes."),
            short("Trouve des exceptions dans la transformation des noms.", "Exceptions correctement citées."),
            short("Complète une liste de noms au féminin.", "Liste complétée correctement."),
            short("Remplace un nom masculin par son féminin.", "Nom féminin correct."),
            short("Écris des phrases avec des noms masculins et féminins.", "Phrases correctes."),
            short("Identifie le genre des noms dans une phrase.", "Genre correctement identifié."),
            short("Change les noms au féminin en tenant compte des règles de grammaire.", "Règles bien appliquées."),
            short("Trouve des noms qui n'ont pas de forme féminine.", "Exemples valides."),
            short("Écris une histoire en utilisant à la fois des noms masculins et féminins.", "Histoire correcte avec les deux genres."),
            short("Accorde les adjectifs avec le nom au féminin ou au masculin.", "Accords corrects."),
        ],
    },
    {
        "theme": "PLURIEL_NOMS",
        "title": "Le pluriel des noms (règle générale)",
        "content": """
<h2 style="color:#0f766e">Le pluriel des noms (règle générale)</h2>
<p>En général, pour former le pluriel des noms, on ajoute un "s" à la fin du nom.</p>
<p>Cependant, il existe des exceptions pour certains noms qui prennent un "x".</p>
<p>D'autres noms changent complètement de forme au pluriel.</p>
<p>Il faut observer le mot et appliquer la bonne règle.</p>
<p>Le pluriel sert à parler de plusieurs personnes, animaux ou objets.</p>
""".strip(),
        "exercises": [
            short("Mets les noms au pluriel dans des phrases.", "Pluriels corrects dans les phrases."),
            short("Identifie les exceptions dans la formation du pluriel.", "Exceptions correctement identifiées."),
            short("Complète des phrases avec des noms au pluriel.", "Phrases correctement complétées."),
            short("Change des noms au singulier en pluriel.", "Transformations correctes."),
            short("Trouve des noms irréguliers au pluriel.", "Exemples valides."),
            short("Ecris des phrases avec plusieurs noms au pluriel.", "Phrases correctes au pluriel."),
            short("Accorde un adjectif avec le pluriel du nom.", "Accord correct."),
            short("Change une phrase au singulier en une phrase au pluriel.", "Phrase correcte au pluriel."),
            short("Transforme des noms en ajoutant \"s\".", "Noms correctement transformés."),
            short("Identifie les règles du pluriel dans une liste de noms.", "Règles correctement repérées."),
        ],
    },
]


class Command(BaseCommand):
    help = "Crée ou remplace CE1 > Grammaire avec 5 leçons et 10 exercices par leçon."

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

        subjects_qs = Subject.objects.filter(level__in=ce1_levels, name__iexact="Grammaire")
        lessons_qs = Lesson.objects.filter(subject__in=subjects_qs)
        Exercise.objects.filter(lesson__in=lessons_qs).delete()
        lessons_qs.delete()
        subjects_qs.delete()

        subject = Subject.objects.create(level=level, name="Grammaire")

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

        self.stdout.write(self.style.SUCCESS("CE1 > Grammaire mis à jour"))
        self.stdout.write(f"Leçons créées: {lessons_created}")
        self.stdout.write(f"Exercices créés: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
