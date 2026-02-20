from rest_framework.routers import DefaultRouter
from .views import LevelViewSet, SubjectViewSet, LessonViewSet

router = DefaultRouter()
router.register(r"levels", LevelViewSet, basename="level")
router.register(r"subjects", SubjectViewSet, basename="subject")
router.register(r"lessons", LessonViewSet, basename="lesson")

urlpatterns = router.urls
