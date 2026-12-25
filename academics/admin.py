from django.contrib import admin

from .models import AcademicRecord, Assessment, Enrollment, Subject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "teacher", "is_active")
    list_filter = ("is_active",)
    search_fields = ("code", "name", "teacher__username")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "enrolled_at")
    list_filter = ("subject",)
    search_fields = ("student__username", "subject__name")


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "subject",
        "assessment_type",
        "total_marks",
        "due_date",
    )
    list_filter = ("assessment_type", "subject")
    search_fields = ("title", "subject__name")


@admin.register(AcademicRecord)
class AcademicRecordAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "assessment",
        "marks_obtained",
        "graded_by",
        "graded_at",
    )
    list_filter = ("assessment__subject", "assessment__assessment_type")
    search_fields = ("student__username", "assessment__title")
