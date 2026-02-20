from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group

from api.permissions import ROLE_ADMIN, ROLE_ELEVE


class Command(BaseCommand):
    help = "Cree des donnees de demo (niveau, matiere, lecon, exercices)"

    def handle(self, *args, **options):
        from content.models import Level, Subject, Lesson
        from assessment.models import Exercise
        from django.contrib.auth import get_user_model

        User = get_user_model()
        eleve_group, _ = Group.objects.get_or_create(name=ROLE_ELEVE)
        admin_group, _ = Group.objects.get_or_create(name=ROLE_ADMIN)

        level, _ = Level.objects.get_or_create(name="Niveau Demo", order=999)
        subject, _ = Subject.objects.get_or_create(name="Matiere Demo", level=level)
        lesson, _ = Lesson.objects.get_or_create(
            title="Lecon Demo",
            subject=subject,
            defaults={"content": "Ceci est une lecon de demonstration."},
        )

        ex_qcm, _ = Exercise.objects.get_or_create(
            lesson=lesson,
            question="Combien font 2 + 2 ?",
            defaults={
                "type": Exercise.TYPE_QCM,
                "choices_json": ["1", "2", "3", "4"],
                "correct_answer": "4",
                "difficulty": 1,
                "curriculum_tag": "BF_DEMO_LEVEL_SUBJECT",
            },
        )

        ex_short, _ = Exercise.objects.get_or_create(
            lesson=lesson,
            question="Quelle est la couleur du ciel par temps clair ?",
            defaults={
                "type": Exercise.TYPE_SHORT,
                "choices_json": None,
                "correct_answer": "bleu",
                "difficulty": 1,
                "curriculum_tag": "BF_DEMO_LEVEL_SUBJECT",
            },
        )

        demo_email = "demo@tuteur.local"
        demo_username = "demo_student"
        demo_password = "Demo12345@"

        user, created_user = User.objects.get_or_create(
            email=demo_email,
            defaults={"username": demo_username},
        )

        if created_user:
            user.set_password(demo_password)
            user.save()
        user.groups.add(eleve_group)

        admin_email = "admin@tuteur.local"
        admin_username = "demo_admin"
        admin_password = "Admin12345@"
        admin_user, created_admin = User.objects.get_or_create(
            email=admin_email,
            defaults={"username": admin_username, "is_staff": True},
        )
        if created_admin:
            admin_user.set_password(admin_password)
            admin_user.is_staff = True
            admin_user.save()
        elif not admin_user.is_staff:
            admin_user.is_staff = True
            admin_user.save(update_fields=["is_staff"])
        admin_user.groups.add(admin_group)

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("Utilisateur demo :"))
        self.stdout.write(f" Email : {demo_email}")
        self.stdout.write(f" Mot de passe : {demo_password}")
        if created_user:
            self.stdout.write(self.style.SUCCESS("Utilisateur demo cree."))
        else:
            self.stdout.write(self.style.WARNING("Utilisateur demo deja present (mot de passe inchange)."))

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("Utilisateur admin :"))
        self.stdout.write(f" Email : {admin_email}")
        self.stdout.write(f" Mot de passe : {admin_password}")
        if created_admin:
            self.stdout.write(self.style.SUCCESS("Utilisateur admin cree."))
        else:
            self.stdout.write(self.style.WARNING("Utilisateur admin deja present (mot de passe inchange)."))

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("Donnees de demo creees :"))
        self.stdout.write(f" Id niveau : {level.id}")
        self.stdout.write(f" Id matiere : {subject.id}")
        self.stdout.write(f" Id lecon : {lesson.id}")
        self.stdout.write(f" Id exercice QCM : {ex_qcm.id}")
        self.stdout.write(f" Id exercice reponse courte : {ex_short.id}")
