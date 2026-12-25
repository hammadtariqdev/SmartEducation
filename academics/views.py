from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.db import IntegrityError, transaction


from .forms import SubjectForm, EnrollmentForm
from .models import Subject, Enrollment


class ApprovedTeacherRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = "accounts:login"

    def test_func(self):
        return self.request.user.can_access_teacher_workspace

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect("accounts:home")
        return super().handle_no_permission()


class SubjectCreateView(ApprovedTeacherRequiredMixin, View):
    template_name = "academics/subject_form.html"

    def get(self, request):
        return render(
            request,
            self.template_name,
            {"form": SubjectForm()},
        )

    def post(self, request):
        form = SubjectForm(request.POST)

        if form.is_valid():
            subject = form.save(commit=False)
            subject.teacher = request.user
            subject.save()

            messages.success(
                request,
                f"Subject '{subject.name}' was created successfully.",
            )
            return redirect("accounts:teacher_workspace")

        return render(
            request,
            self.template_name,
            {"form": form},
        )


class SubjectDeactivateView(ApprovedTeacherRequiredMixin, View):
    def post(self, request, pk):
        subject = get_object_or_404(
            Subject,
            pk=pk,
            teacher=request.user,
            is_active=True,
        )

        subject.is_active = False
        subject.save(update_fields=["is_active"])

        messages.success(
            request,
            f"Subject '{subject.name}' was deactivated.",
        )

        return redirect("accounts:teacher_workspace")


class SubjectEnrollmentView(ApprovedTeacherRequiredMixin, View):
    template_name = "academics/enrollment.html"

    def get_subject(self, request, pk):
        return get_object_or_404(
            Subject,
            pk=pk,
            teacher=request.user,
            is_active=True,
        )

    def get(self, request, pk):
        subject = self.get_subject(request, pk)

        form = EnrollmentForm(subject=subject)

        enrollments = Enrollment.objects.filter(
            subject=subject,
        ).select_related("student")

        return render(
            request,
            self.template_name,
            {
                "subject": subject,
                "form": form,
                "enrollments": enrollments,
            },
        )

    def post(self, request, pk):
        subject = self.get_subject(request, pk)
        form = EnrollmentForm(request.POST, subject=subject)

        if form.is_valid():
            try:
                with transaction.atomic():
                    Enrollment.objects.create(
                        student=form.student,
                        subject=subject,
                    )
            except IntegrityError:
                form.add_error(
                    "student_platform_id",
                    "This student is already enrolled in this subject.",
                )
            else:
                messages.success(
                    request,
                    f"{form.student.username} was enrolled in {subject.code}.",
                )
                return redirect(
                    "academics:subject_enrollment",
                    pk=subject.pk,
                )

        enrollments = Enrollment.objects.filter(
            subject=subject,
        ).select_related("student")

        return render(
            request,
            self.template_name,
            {
                "subject": subject,
                "form": form,
                "enrollments": enrollments,
            },
        )
