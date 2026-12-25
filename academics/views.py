from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View


from .forms import SubjectForm
from .models import Subject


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
