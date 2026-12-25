from django.urls import path

from .views import (
    AdminWorkspaceView,
    RoleHomeView,
    StudentDashboardView,
    StudentRegistrationView,
    TeacherApplicationStatusView,
    TeacherRegistrationView,
    TeacherWorkspaceView,
    UserLoginView,
    UserLogoutView,
)

app_name = "accounts"

urlpatterns = [
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", UserLogoutView.as_view(), name="logout"),
    path("home/", RoleHomeView.as_view(), name="home"),
    path("student/", StudentDashboardView.as_view(), name="student_dashboard"),
    path("teacher/", TeacherWorkspaceView.as_view(), name="teacher_workspace"),
    path("administrator/", AdminWorkspaceView.as_view(), name="admin_workspace"),
    path(
        "register/student/",
        StudentRegistrationView.as_view(),
        name="register_student",
    ),
    path(
        "register/teacher/",
        TeacherRegistrationView.as_view(),
        name="register_teacher",
    ),
    path(
        "teacher/application-status/",
        TeacherApplicationStatusView.as_view(),
        name="teacher_application_status",
    ),
]
