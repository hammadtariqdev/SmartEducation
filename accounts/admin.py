
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "teacher_status",
        "is_active",
        "is_staff",
    )

    list_filter = (
        "role",
        "teacher_status",
        "is_active",
        "is_staff",
    )

    fieldsets = UserAdmin.fieldsets + (
        (
            "Platform Access",
            {
                "fields": (
                    "role",
                    "teacher_status",
                )
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Platform Access",
            {
                "fields": (
                    "role",
                    "teacher_status",
                )
            },
        ),
    )

    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
    )

    actions = (
        "approve_teacher_applications",
        "reject_teacher_applications",
    )

    @admin.action(description="Approve selected pending teacher applications")
    def approve_teacher_applications(self, request, queryset):
        updated = queryset.filter(
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.PENDING,
        ).update(
            teacher_status=User.TeacherStatus.APPROVED,
        )

        self.message_user(
            request,
            f"{updated} teacher application(s) approved.",
        )

    @admin.action(description="Reject selected pending teacher applications")
    def reject_teacher_applications(self, request, queryset):
        updated = queryset.filter(
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.PENDING,
        ).update(
            teacher_status=User.TeacherStatus.REJECTED,
        )

        self.message_user(
            request,
            f"{updated} teacher application(s) rejected.",
        )
