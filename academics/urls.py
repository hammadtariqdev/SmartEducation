from django.urls import path

from .views import (
    SubjectCreateView,
    SubjectDeactivateView,
    SubjectEnrollmentView,
)

app_name = "academics"

urlpatterns = [
    path(
        "subjects/create/",
        SubjectCreateView.as_view(),
        name="subject_create",
    ),
    path(
        "subjects/<int:pk>/deactivate/",
        SubjectDeactivateView.as_view(),
        name="subject_deactivate",
    ),
    path(
        "subjects/<int:pk>/enrollment/",
        SubjectEnrollmentView.as_view(),
        name="subject_enrollment",
    ),
]
