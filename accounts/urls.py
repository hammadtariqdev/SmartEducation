from django.urls import path

from .views import (
    AdminWorkspaceView,
    RoleHomeView,
    StudentDashboardView,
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
]