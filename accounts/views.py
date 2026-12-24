
from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View

from .forms import LoginForm
from .models import User


class UserLoginView(LoginView):
    template_name = "auth/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)

        if form.cleaned_data.get("remember"):
            self.request.session.set_expiry(60 * 60 * 24 * 14)
        else:
            self.request.session.set_expiry(0)

        return response

    def get_success_url(self):
        return self.get_redirect_url() or reverse_lazy("accounts:home")


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("accounts:login")


class RoleHomeView(LoginRequiredMixin, View):
    login_url = "accounts:login"

    def get(self, request):
        if request.user.role == User.Role.STUDENT:
            return redirect("accounts:student_dashboard")

        if request.user.role == User.Role.TEACHER:
            return redirect("accounts:teacher_workspace")

        if request.user.role == User.Role.ADMIN:
            return redirect("accounts:admin_workspace")

        logout(request)
        return redirect("accounts:login")


class StudentDashboardView(LoginRequiredMixin, UserPassesTestMixin, View):
    login_url = "accounts:login"

    def test_func(self):
        return self.request.user.role == User.Role.STUDENT

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect("accounts:home")
        return super().handle_no_permission()

    def get(self, request):
        return render(request, "dashboard/student.html")


class TeacherWorkspaceView(LoginRequiredMixin, UserPassesTestMixin, View):
    login_url = "accounts:login"

    def test_func(self):
        return self.request.user.role == User.Role.TEACHER

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect("accounts:home")
        return super().handle_no_permission()

    def get(self, request):
        return render(
            request,
            "dashboard/role_placeholder.html",
            {"workspace_title": "Teacher Workspace"},
        )


class AdminWorkspaceView(LoginRequiredMixin, UserPassesTestMixin, View):
    login_url = "accounts:login"

    def test_func(self):
        return self.request.user.role == User.Role.ADMIN

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect("accounts:home")
        return super().handle_no_permission()

    def get(self, request):
        return render(
            request,
            "dashboard/role_placeholder.html",
            {"workspace_title": "Administrator Workspace"},
        )
