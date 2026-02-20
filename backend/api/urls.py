from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import StudentDashboardView, health, user_profile
from content.api_views import LevelViewSet, SubjectViewSet, LessonViewSet
from assessment.api_views import (
    ExerciseViewSet,
    SubmissionViewSet,
    SubmitQuizView,
    QuizLeaderboardView,
    QuizMyHistoryView,
)
from .auth_views import register, login, me, whoami
from rest_framework_simplejwt.views import TokenRefreshView
from progress.api_views import ProgressOverview, RecommendationsView, MarkLessonComplete
from gamification.api_views import MyGamificationView
from mastery.api_views import RevisionTodayView, MasteryMeView
from adaptive.api_views import AdaptiveNextExercisesView, AdaptiveRecommendationView
from classroom.api_views import (
    AdminClassAssignmentsView,
    AdminClassDetailView,
    AdminClassListCreateView,
    AdminClassStudentsView,
    MyClassesView,
)
from .admin_views import (
    AdminLevelViewSet,
    AdminSubjectViewSet,
    AdminLessonViewSet,
    AdminExerciseViewSet,
    AdminAnalyticsView,
    AdminStudentsStatsView,
    AdminUsersListView,
)

router = DefaultRouter()
router.register(r'levels', LevelViewSet, basename='level')
router.register(r'subjects', SubjectViewSet, basename='subject')
router.register(r'lessons', LessonViewSet, basename='lesson')
router.register(r'exercises', ExerciseViewSet, basename='exercise')
router.register(r'submissions', SubmissionViewSet, basename='submission')
router.register(r'admin/levels', AdminLevelViewSet, basename='admin-level')
router.register(r'admin/subjects', AdminSubjectViewSet, basename='admin-subject')
router.register(r'admin/lessons', AdminLessonViewSet, basename='admin-lesson')
router.register(r'admin/exercises', AdminExerciseViewSet, basename='admin-exercise')

urlpatterns = [
    path('health/', health, name='health'),
    # auth endpoints
    path('auth/register/', register, name='auth_register'),
    path('auth/login/', login, name='auth_login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/me/', me, name='auth_me'),
    path('auth/whoami/', whoami, name='auth_whoami'),
    path('user/profile/', user_profile, name='user_profile'),
    path('student/dashboard/', StudentDashboardView.as_view(), name='student_dashboard'),
    path('progress/overview/', ProgressOverview.as_view(), name='progress_overview'),
    path('progress/recommendations/', RecommendationsView.as_view(), name='progress_recommendations'),
    path('progress/mark-lesson-complete/', MarkLessonComplete.as_view(), name='progress_mark_lesson'),
    path('gamification/me/', MyGamificationView.as_view(), name='gamification_me'),
    path('revision/today/', RevisionTodayView.as_view(), name='revision_today'),
    path('mastery/me/', MasteryMeView.as_view(), name='mastery_me'),
    path('adaptive/next-exercises/', AdaptiveNextExercisesView.as_view(), name='adaptive_next_exercises'),
    path('adaptive/recommendation/', AdaptiveRecommendationView.as_view(), name='adaptive_recommendation'),
    path('me/classes/', MyClassesView.as_view(), name='me_classes'),
    path('admin/stats/', AdminStudentsStatsView.as_view(), name='admin_students_stats'),
    path('admin/analytics/', AdminAnalyticsView.as_view(), name='admin_analytics'),
    path('admin/users/', AdminUsersListView.as_view(), name='admin_users'),
    path('admin/classes/', AdminClassListCreateView.as_view(), name='admin_classes_list_create'),
    path('admin/classes/<int:class_id>/', AdminClassDetailView.as_view(), name='admin_classes_detail'),
    path('admin/classes/<int:class_id>/students/', AdminClassStudentsView.as_view(), name='admin_classes_students'),
    path('admin/classes/<int:class_id>/assignments/', AdminClassAssignmentsView.as_view(), name='admin_classes_assignments'),
    path('submit-quiz/', SubmitQuizView.as_view(), name='submit_quiz'),
    path('quiz/submit/', SubmitQuizView.as_view(), name='quiz_submit'),
    path('exercises/submit-batch/', SubmitQuizView.as_view(), name='exercises_submit_batch'),
    path('quiz/leaderboard/', QuizLeaderboardView.as_view(), name='quiz_leaderboard'),
    path('quiz/my-history/', QuizMyHistoryView.as_view(), name='quiz_my_history'),
    path('ai/', include('ai.urls')),
]

# append router URLs after health to keep health endpoint stable
urlpatterns += router.urls
