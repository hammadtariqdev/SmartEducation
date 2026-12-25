from decimal import Decimal

from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic.edit import FormView

from academics.models import AcademicRecord, Assessment, Enrollment, Subject

from .forms import LoginForm, RegistrationForm
from .models import User, generate_platform_id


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
        user = request.user

        if user.role == User.Role.STUDENT:
            return redirect("accounts:student_dashboard")

        if user.role == User.Role.TEACHER:
            if user.can_access_teacher_workspace:
                return redirect("accounts:teacher_workspace")

            return redirect("accounts:teacher_application_status")

        if user.role == User.Role.ADMIN:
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
        student = request.user

        enrollments = Enrollment.objects.filter(
            student=student,
            subject__is_active=True,
        ).select_related("subject", "subject__teacher")

        records = list(
            AcademicRecord.objects.filter(
                student=student,
            )
            .select_related("assessment", "assessment__subject")
            .order_by("-graded_at")
        )

        subject_totals = {}

        for record in records:
            subject_id = record.assessment.subject_id

            if subject_id not in subject_totals:
                subject_totals[subject_id] = {
                    "obtained": Decimal("0"),
                    "possible": Decimal("0"),
                    "count": 0,
                }

            subject_totals[subject_id]["obtained"] += record.marks_obtained
            subject_totals[subject_id]["possible"] += record.assessment.total_marks
            subject_totals[subject_id]["count"] += 1

        subjects = []

        for enrollment in enrollments:
            subject = enrollment.subject
            totals = subject_totals.get(subject.id)

            percentage = None

            if totals and totals["possible"] > 0:
                percentage = round(
                    float(totals["obtained"] / totals["possible"] * 100),
                    1,
                )

            subjects.append(
                {
                    "subject": subject,
                    "percentage": percentage,
                    "assessment_count": totals["count"] if totals else 0,
                }
            )

        total_obtained = sum(
            (record.marks_obtained for record in records),
            Decimal("0"),
        )
        total_possible = sum(
            (record.assessment.total_marks for record in records),
            Decimal("0"),
        )

        overall_percentage = None

        if total_possible > 0:
            overall_percentage = round(
                float(total_obtained / total_possible * 100),
                1,
            )

        pending_assessments = (
            Assessment.objects.filter(
                subject__enrollments__student=student,
            )
            .exclude(
                records__student=student,
            )
            .distinct()
            .count()
        )

        context = {
            "subjects": subjects,
            "overall_percentage": overall_percentage,
            "completed_assessments": len(records),
            "pending_assessments": pending_assessments,
            "recent_records": records[:8],
        }

        return render(request, "dashboard/student.html", context)


class TeacherWorkspaceView(LoginRequiredMixin, UserPassesTestMixin, View):
    login_url = "accounts:login"

    def test_func(self):
        return self.request.user.can_access_teacher_workspace

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect("accounts:home")
        return super().handle_no_permission()

    def get(self, request):
        subjects = (
            Subject.objects.filter(
                teacher=request.user,
                is_active=True,
            )
            .annotate(
                student_count=Count("enrollments", distinct=True),
                assessment_count=Count("assessments", distinct=True),
            )
            .prefetch_related("enrollments__student")
        )

        context = {
            "platform_id": request.user.username,
            "subjects": subjects,
            "subject_count": subjects.count(),
            "student_count": Enrollment.objects.filter(
                subject__teacher=request.user,
                subject__is_active=True,
            )
            .values("student_id")
            .distinct()
            .count(),
            "assessment_count": Assessment.objects.filter(
                subject__teacher=request.user,
                subject__is_active=True,
            ).count(),
        }

        return render(request, "dashboard/teacher.html", context)


class TeacherApplicationStatusView(LoginRequiredMixin, UserPassesTestMixin, View):
    login_url = "accounts:login"

    def test_func(self):
        return self.request.user.role == User.Role.TEACHER

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect("accounts:home")
        return super().handle_no_permission()

    def get(self, request):
        if request.user.can_access_teacher_workspace:
            return redirect("accounts:teacher_workspace")

        return render(
            request,
            "auth/teacher_application_status.html",
            {
                "teacher_status": request.user.teacher_status,
                "platform_id": request.user.username,
            },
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


class RegistrationView(FormView):
    template_name = "auth/register.html"
    form_class = RegistrationForm
    role = None

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("accounts:home")

        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save(commit=False)
        user.role = self.role

        if self.role == User.Role.TEACHER:
            user.teacher_status = User.TeacherStatus.PENDING
        else:
            user.teacher_status = User.TeacherStatus.NOT_APPLICABLE

        # Retry if an extremely unlikely generated ID collision occurs.
        for attempt in range(10):
            user.username = generate_platform_id(self.role)

            try:
                with transaction.atomic():
                    user.save()
                break
            except IntegrityError:
                if attempt == 9:
                    raise

        login(self.request, user)

        if self.role == User.Role.TEACHER:
            return redirect("accounts:teacher_application_status")

        return redirect("accounts:student_dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["account_type"] = (
            "student" if self.role == User.Role.STUDENT else "teacher"
        )

        return context


class StudentRegistrationView(RegistrationView):
    role = User.Role.STUDENT


class TeacherRegistrationView(RegistrationView):
    role = User.Role.TEACHER
