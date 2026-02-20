from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_CE1_ARITHMETIQUE"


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
        "theme": "NOMBRES_500_999",
        "title": "Les nombres de 500 à 999",
        "content": """
<h2 style="color:#0f766e">Les nombres de 500 à 999</h2>
<p>On apprend à lire et à écrire les nombres entre 500 et 999.</p>
<p>Ces nombres contiennent des centaines, des dizaines et des unités.</p>
<p>Exemple : 742 = 7 centaines, 4 dizaines, 2 unités.</p>
<p>Il faut bien reconnaître chaque partie du nombre.</p>
<p>Cela aide à comparer, ranger et utiliser les nombres correctement.</p>
""".strip(),
        "exercises": [
            short("Écrire les nombres de 500 à 999 en lettres.", "Réponse correcte en lettres."),
            short("Trouver la dizaine de chaque nombre donné.", "Dizaine correctement trouvée."),
            short("Compléter les nombres manquants entre 500 et 999.", "Nombres manquants corrects."),
            short("Associer un nombre écrit à son chiffre.", "Association correcte."),
            short("Compléter une séquence de nombres.", "Séquence correcte."),
            short("Trouver les erreurs dans des nombres écrits.", "Erreurs correctement identifiées."),
            short("Classer les nombres du plus petit au plus grand.", "Classement correct."),
            short("Écrire des nombres en centaines.", "Décomposition en centaines correcte."),
            short("Lire les nombres en utilisant des mots.", "Lecture correcte."),
            short("Faire correspondre des nombres écrits à des chiffres.", "Correspondance correcte."),
        ],
    },
    {
        "theme": "SENS_MULTIPLICATION",
        "title": "Le sens de la multiplication",
        "content": """
<h2 style="color:#0f766e">Le sens de la multiplication</h2>
<p>La multiplication est une addition répétée.</p>
<p>Par exemple 3 × 4 signifie 4 + 4 + 4.</p>
<p>Elle permet de compter plus vite des groupes identiques.</p>
<p>Les deux nombres multipliés s’appellent des facteurs.</p>
<p>Comprendre ce sens aide à résoudre des problèmes du quotidien.</p>
""".strip(),
        "exercises": [
            short("Multiplier des nombres simples comme 2×3, 4×5.", "Produits corrects."),
            short("Écrire la multiplication sous forme d'addition répétée.", "Écriture correcte."),
            short("Compléter des phrases en utilisant la multiplication.", "Phrase complétée correctement."),
            short("Résoudre des problèmes de multiplication simples.", "Problème résolu correctement."),
            short("Trouver le produit de différents nombres.", "Produits corrects."),
            short("Comprendre le terme \"facteur\" dans la multiplication.", "Définition correcte."),
            short("Multiplier des nombres jusqu'à 10.", "Multiplications correctes."),
            short("Trouver des exemples de la multiplication dans la vie quotidienne.", "Exemples valides."),
            short("Résoudre des problèmes avec des images.", "Résolution correcte."),
            short("Apprendre les tables de multiplication jusqu'à 10.", "Récitation correcte."),
        ],
    },
    {
        "theme": "SENS_DIVISION",
        "title": "Le sens de la division",
        "content": """
<h2 style="color:#0f766e">Le sens de la division</h2>
<p>La division est l’opération inverse de la multiplication.</p>
<p>Elle sert à partager une quantité en parts égales.</p>
<p>Exemple : 12 ÷ 3 = 4, donc 12 objets partagés en 3 groupes donnent 4.</p>
<p>Le résultat d’une division s’appelle le quotient.</p>
<p>Parfois il reste des objets : on parle de reste.</p>
""".strip(),
        "exercises": [
            short("Résoudre des divisions simples comme 6÷2.", "Résultat correct."),
            short("Compléter des divisions manquantes.", "Compléments corrects."),
            short("Expliquer le concept de \"quotient\".", "Définition correcte."),
            short("Diviser des nombres avec un reste.", "Division avec reste correcte."),
            short("Utiliser des objets pour comprendre la division.", "Partage correct."),
            short("Résoudre des problèmes de partage.", "Problème résolu correctement."),
            short("Compléter des tableaux de division.", "Tableau complété correctement."),
            short("Diviser des nombres en parts égales.", "Partage correct."),
            short("Trouver des erreurs dans des résultats de divisions.", "Erreurs identifiées."),
            short("Relier la division à la multiplication.", "Lien correctement expliqué."),
        ],
    },
    {
        "theme": "ADDITION_RETENUE",
        "title": "L'addition avec retenue",
        "content": """
<h2 style="color:#0f766e">L'addition avec retenue</h2>
<p>Quand la somme des unités dépasse 9, on fait une retenue.</p>
<p>On écrit l’unité et on reporte la dizaine dans la colonne suivante.</p>
<p>Cette méthode s’utilise dans les additions en colonnes.</p>
<p>Elle permet d’éviter les erreurs de calcul.</p>
<p>Il faut bien aligner les unités, dizaines et centaines.</p>
""".strip(),
        "exercises": [
            short("Ajouter des nombres avec retenue.", "Addition correcte."),
            short("Résoudre des problèmes d'addition avec retenue.", "Problème résolu correctement."),
            short("Compléter des calculs avec retenue.", "Calcul complété correctement."),
            short("Expliquer pourquoi une retenue est nécessaire.", "Explication correcte."),
            short("Écrire des calculs de plus de 10 en ajoutant les retenues.", "Calculs corrects."),
            short("Additionner plusieurs nombres dans une colonne.", "Somme correcte."),
            short("Résoudre des additions avec des nombres plus grands.", "Résultat correct."),
            short("Compléter des suites d'addition.", "Suite correcte."),
            short("Vérifier si une addition a été bien effectuée.", "Vérification correcte."),
            short("Expliquer le rôle de la colonne des unités.", "Rôle correctement expliqué."),
        ],
    },
    {
        "theme": "SOUSTRACTION_RETENUE",
        "title": "La soustraction avec retenue",
        "content": """
<h2 style="color:#0f766e">La soustraction avec retenue</h2>
<p>En soustraction, on emprunte quand le chiffre du haut est plus petit que celui du bas.</p>
<p>On prend une dizaine dans la colonne de gauche.</p>
<p>Cette dizaine devient 10 unités qu’on ajoute à la colonne en cours.</p>
<p>Ensuite on soustrait normalement.</p>
<p>La méthode demande de bien respecter les colonnes des unités et des dizaines.</p>
""".strip(),
        "exercises": [
            short("Soustraire des nombres avec retenue.", "Soustraction correcte."),
            short("Compléter des calculs de soustraction avec retenue.", "Calcul complété correctement."),
            short("Expliquer la méthode d’emprunt.", "Explication correcte."),
            short("Résoudre des soustractions avec emprunt.", "Résultat correct."),
            short("Exercer la soustraction avec deux chiffres.", "Soustraction correcte."),
            short("Calculer des soustractions dans des problèmes.", "Problème résolu correctement."),
            short("Vérifier le résultat d'une soustraction.", "Vérification correcte."),
            short("Compléter des problèmes de soustraction à plusieurs étapes.", "Étapes correctes."),
            short("Appliquer la soustraction dans des situations réelles.", "Application correcte."),
            short("Expliquer l’importance de la colonne des unités dans la soustraction.", "Importance correctement expliquée."),
        ],
    },
]


class Command(BaseCommand):
    help = "Crée ou remplace CE1 > Arithmétique avec 5 leçons et 10 exercices par leçon."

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
            Q(name__iexact="Arithmétique") | Q(name__iexact="Arithmetique")
        )
        lessons_qs = Lesson.objects.filter(subject__in=subjects_qs)
        Exercise.objects.filter(lesson__in=lessons_qs).delete()
        lessons_qs.delete()
        subjects_qs.delete()

        subject = Subject.objects.create(level=level, name="Arithmétique")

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

        self.stdout.write(self.style.SUCCESS("CE1 > Arithmétique mis à jour"))
        self.stdout.write(f"Leçons créées: {lessons_created}")
        self.stdout.write(f"Exercices créés: {exercises_created}")
        self.stdout.write(f"subject_id={subject.id}")
        self.stdout.write(f"level_id={level.id}")
