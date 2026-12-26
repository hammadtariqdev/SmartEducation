from django.urls import path

from .agent_views import agent_learning_view
from .ai_views import ai_learning_view
from .views import (
    AssessmentDetailView,
    AssessmentGradeView,
    StudentAssessmentListView,
    SubjectAssessmentView,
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
    path(
        "subjects/<int:pk>/assessments/",
        SubjectAssessmentView.as_view(),
        name="subject_assessments",
    ),
    path(
        "assessments/<int:pk>/",
        AssessmentDetailView.as_view(),
        name="assessment_detail",
    ),
    path(
        "assessments/<int:pk>/students/<int:student_id>/grade/",
        AssessmentGradeView.as_view(),
        name="assessment_grade",
    ),
    path(
        "my-assessments/",
        StudentAssessmentListView.as_view(),
        name="student_assessments",
    ),
    path("ai-learning/", ai_learning_view, name="ai_learning"),
    path("agent-learning/", agent_learning_view, name="agent_learning"),
]
