from datetime import timedelta

from django.contrib.auth.models import User
from django.db.models import Avg, Count, Q
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, SAFE_METHODS
from rest_framework.response import Response
from rest_framework.views import APIView

from api.permissions import IsAdminUserCustom, ROLE_ADMIN, ROLE_ELEVE, get_user_role
from assessment.models import Exercise, Submission
from assessment.serializers import ExerciseAdminSerializer, ExercisePublicSerializer
from content.models import Lesson, Level, Subject
from content.serializers import LessonSerializer, LevelSerializer, SubjectSerializer
from gamification.models import GamificationProfile
from mastery.models import MasteryScore
from progress.models import Mastery


class AdminLevelViewSet(viewsets.ModelViewSet):
    queryset = Level.objects.all().order_by("order")
    serializer_class = LevelSerializer

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsAuthenticated()]
            return [IsAuthenticated(), IsAdminUserCustom()]


class AdminSubjectViewSet(viewsets.ModelViewSet):
    serializer_class = SubjectSerializer

    def get_queryset(self):
        queryset = Subject.objects.select_related("level").all().order_by("level__order", "name")
        level_id = self.request.query_params.get("level_id")
        if level_id:
            queryset = queryset.filter(level_id=level_id)
        return queryset

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminUserCustom()]


class AdminLessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.select_related("subject__level").all().order_by("subject__level__order", "order_index", "-created_at")
    serializer_class = LessonSerializer

    def get_queryset(self):
        queryset = Lesson.objects.select_related("subject__level").all().order_by("subject__level__order", "order_index", "-created_at")
        subject_id = self.request.query_params.get("subject_id")
        search = self.request.query_params.get("search")

        if subject_id:
            queryset = queryset.filter(subject_id=subject_id)
        if search:
            queryset = queryset.filter(title__icontains=search)
        return queryset

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminUserCustom()]


class AdminExerciseViewSet(viewsets.ModelViewSet):
    queryset = Exercise.objects.select_related("lesson__subject__level").all().order_by("difficulty", "id")

    def get_queryset(self):
        queryset = Exercise.objects.select_related("lesson__subject__level").all().order_by("difficulty", "id")
        lesson_id = self.request.query_params.get("lesson_id")
        if lesson_id:
            queryset = queryset.filter(lesson_id=lesson_id)
        return queryset

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminUserCustom()]

    def get_serializer_class(self):
        if get_user_role(self.request.user) == ROLE_ADMIN:
            return ExerciseAdminSerializer
        return ExercisePublicSerializer


class AdminStudentsStatsView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserCustom]

    def get(self, request):
        student_usernames = set(
            User.objects.filter(groups__name__in=["Eleve", "ROLE_ELEVE"]).values_list("username", flat=True)
        )
        students_qs = User.objects.filter(
            Q(username__in=student_usernames) | Q(groups__name__in=["Eleve", "ROLE_ELEVE"])
        ).distinct()

        total_students = students_qs.count()
        total_admins = User.objects.filter(groups__name__in=["Admin", "ROLE_ADMIN"]).distinct().count()

        top_students = (
            GamificationProfile.objects.select_related("user")
            .filter(user__in=students_qs)
            .order_by("-xp_total", "-streak_days")[:8]
        )
        top_students_data = [
            {
                "username": row.user.username,
                "xp_total": row.xp_total or 0,
                "streak_days": row.streak_days or 0,
            }
            for row in top_students
        ]

        mastery_distribution = (
            Mastery.objects.filter(user__in=students_qs)
            .aggregate(
                low=Count("id", filter=Q(mastery_score__lt=40)),
                medium=Count("id", filter=Q(mastery_score__gte=40, mastery_score__lt=70)),
                high=Count("id", filter=Q(mastery_score__gte=70)),
            )
        )

        return Response(
            {
                "roles": {"admin": ROLE_ADMIN, "eleve": ROLE_ELEVE},
                "total_students": total_students,
                "total_admins": total_admins,
                "top_students": top_students_data,
                "mastery_distribution": mastery_distribution,
            }
        )


class AdminAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserCustom]

    def get(self, request):
        now = timezone.now()
        today = now.date()
        seven_days_ago = now - timedelta(days=7)

        users_total = User.objects.count()
        users_admins = User.objects.filter(
            Q(is_superuser=True) | Q(is_staff=True) | Q(groups__name__in=["Admin", "ROLE_ADMIN", "ADMIN"])
        ).distinct().count()
        users_students = max(users_total - users_admins, 0)

        lessons_total = Lesson.objects.count()
        exercises_total = Exercise.objects.count()
        submissions_total = Submission.objects.count()
        submissions_today = Submission.objects.filter(created_at__date=today).count()

        active_users_7d = (
            Submission.objects.filter(created_at__gte=seven_days_ago, user__isnull=False)
            .values("user_id")
            .distinct()
            .count()
        )

        top_subjects_rows = (
            Submission.objects
            .select_related("exercise__lesson__subject")
            .values("exercise__lesson__subject_id", "exercise__lesson__subject__name")
            .annotate(count=Count("id"))
            .order_by("-count")[:5]
        )
        top_subjects_by_submissions = [
            {
                "subject_id": row["exercise__lesson__subject_id"],
                "subject_name": row["exercise__lesson__subject__name"],
                "count": row["count"],
            }
            for row in top_subjects_rows
        ]

        mastery_agg = MasteryScore.objects.aggregate(avg_mastery=Avg("mastery_score"))
        mastery_summary = {
            "avg_mastery": round(float(mastery_agg.get("avg_mastery") or 0.0), 2),
            "low_mastery_count": MasteryScore.objects.filter(mastery_score__lt=40).count(),
        }

        return Response(
            {
                "users_total": users_total,
                "users_students": users_students,
                "users_admins": users_admins,
                "lessons_total": lessons_total,
                "exercises_total": exercises_total,
                "submissions_total": submissions_total,
                "submissions_today": submissions_today,
                "active_users_7d": active_users_7d,
                "top_subjects_by_submissions": top_subjects_by_submissions,
                "mastery_summary": mastery_summary,
            }
        )


class AdminUsersListView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserCustom]

    def get(self, request):
        users = (
            User.objects.all()
            .order_by("-date_joined")
            .values("id", "username", "email", "is_active", "is_staff", "is_superuser", "last_login", "date_joined")
        )
        return Response(list(users))
