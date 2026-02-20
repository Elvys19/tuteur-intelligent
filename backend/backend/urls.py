from django.contrib import admin
from django.urls import path, include
from assessment.api_views import SubmitQuizView
from assessment.api_views import SubmissionViewSet

root_submissions_view = SubmissionViewSet.as_view({"post": "create"})

urlpatterns = [
    path("admin/", admin.site.urls),
    path("submit-quiz/", SubmitQuizView.as_view(), name="submit_quiz_root"),
    path("submissions/", root_submissions_view, name="submissions_root"),
    path("api/", include("api.urls")),
]
