from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from .forms import AssessmentForm, EnrollmentForm, GradeForm, SubjectForm
from .models import AcademicRecord, Assessment, Enrollment, Subject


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


class SubjectAssessmentView(ApprovedTeacherRequiredMixin, View):
    template_name = "academics/assessments.html"

    def get_subject(self, request, pk):
        return get_object_or_404(
            Subject,
            pk=pk,
            teacher=request.user,
            is_active=True,
        )

    def get(self, request, pk):
        subject = self.get_subject(request, pk)
        assessments = subject.assessments.all()

        return render(
            request,
            self.template_name,
            {
                "subject": subject,
                "assessments": assessments,
                "form": AssessmentForm(),
            },
        )

    def post(self, request, pk):
        subject = self.get_subject(request, pk)
        form = AssessmentForm(request.POST)

        if form.is_valid():
            assessment = form.save(commit=False)
            assessment.subject = subject
            assessment.created_by = request.user
            assessment.save()

            messages.success(request, "Assessment created successfully.")
            return redirect(
                "academics:subject_assessments",
                pk=subject.pk,
            )

        return render(
            request,
            self.template_name,
            {
                "subject": subject,
                "assessments": subject.assessments.all(),
                "form": form,
            },
        )


class AssessmentDetailView(ApprovedTeacherRequiredMixin, View):
    template_name = "academics/assessment_detail.html"

    def get_assessment(self, request, pk):
        return get_object_or_404(
            Assessment.objects.select_related("subject"),
            pk=pk,
            subject__teacher=request.user,
            subject__is_active=True,
        )

    def get_context(
        self,
        assessment,
        bound_form=None,
        bound_student_id=None,
    ):
        enrollments = list(
            Enrollment.objects.filter(subject=assessment.subject).select_related(
                "student"
            )
        )

        records = {
            record.student_id: record
            for record in AcademicRecord.objects.filter(
                assessment=assessment,
            )
        }

        for enrollment in enrollments:
            enrollment.record = records.get(enrollment.student_id)

            if enrollment.student_id == bound_student_id and bound_form:
                enrollment.grade_form = bound_form
            elif enrollment.record:
                enrollment.grade_form = GradeForm(
                    assessment=assessment,
                    initial={
                        "marks_obtained": enrollment.record.marks_obtained,
                        "feedback": enrollment.record.feedback,
                    },
                )
            else:
                enrollment.grade_form = GradeForm(assessment=assessment)

        return {
            "assessment": assessment,
            "enrollments": enrollments,
        }

    def get(self, request, pk):
        assessment = self.get_assessment(request, pk)

        return render(
            request,
            self.template_name,
            self.get_context(assessment),
        )


class AssessmentGradeView(ApprovedTeacherRequiredMixin, View):
    def post(self, request, pk, student_id):
        assessment = get_object_or_404(
            Assessment.objects.select_related("subject"),
            pk=pk,
            subject__teacher=request.user,
            subject__is_active=True,
        )

        enrollment = get_object_or_404(
            Enrollment,
            subject=assessment.subject,
            student_id=student_id,
        )

        form = GradeForm(request.POST, assessment=assessment)

        if form.is_valid():
            try:
                with transaction.atomic():
                    AcademicRecord.objects.update_or_create(
                        assessment=assessment,
                        student=enrollment.student,
                        defaults={
                            "marks_obtained": form.cleaned_data["marks_obtained"],
                            "feedback": form.cleaned_data["feedback"],
                            "graded_by": request.user,
                        },
                    )
            except IntegrityError:
                messages.error(
                    request,
                    "The grade could not be saved. Please try again.",
                )
            else:
                messages.success(
                    request,
                    f"Grade saved for {enrollment.student.username}.",
                )

                return redirect(
                    "academics:assessment_detail",
                    pk=assessment.pk,
                )
        else:
            messages.error(
                request,
                f"Invalid grade for {enrollment.student.username}. "
                "Please correct the values and try again.",
            )

        view = AssessmentDetailView()

        return render(
            request,
            "academics/assessment_detail.html",
            view.get_context(
                assessment,
                bound_form=form,
                bound_student_id=enrollment.student_id,
            ),
        )


class StudentAssessmentListView(LoginRequiredMixin, UserPassesTestMixin, View):
    login_url = "accounts:login"
    template_name = "academics/student_assessments.html"

    def test_func(self):
        return self.request.user.role == "student"

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect("accounts:home")
        return super().handle_no_permission()

    def get(self, request):
        student = request.user

        assessments = list(
            Assessment.objects.filter(
                subject__enrollments__student=student,
                subject__is_active=True,
            )
            .select_related("subject")
            .distinct()
        )

        records = {
            record.assessment_id: record
            for record in AcademicRecord.objects.filter(
                student=student,
                assessment__in=assessments,
            )
        }

        for assessment in assessments:
            assessment.student_record = records.get(assessment.pk)

        return render(
            request,
            self.template_name,
            {"assessments": assessments},
        )
