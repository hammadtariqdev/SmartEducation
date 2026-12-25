import secrets

from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


def generate_platform_id(role):
    prefixes = {
        User.Role.STUDENT: "STD",
        User.Role.TEACHER: "TCH",
    }

    if role not in prefixes:
        raise ValueError("Platform IDs can only be generated for students or teachers.")

    prefix = prefixes[role]

    for _ in range(10):
        candidate = f"{prefix}-{secrets.token_hex(5).upper()}"

        if not User.objects.filter(username=candidate).exists():
            return candidate

    raise RuntimeError("Unable to generate a unique platform ID.")


class CustomUserManager(UserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("role", self.model.Role.ADMIN)
        return super().create_superuser(username, email, password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        TEACHER = "teacher", "Teacher"
        ADMIN = "admin", "Administrator"

    class TeacherStatus(models.TextChoices):
        NOT_APPLICABLE = "not_applicable", "Not applicable"
        PENDING = "pending", "Pending approval"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT,
        db_index=True,
    )

    teacher_status = models.CharField(
        max_length=20,
        choices=TeacherStatus.choices,
        default=TeacherStatus.NOT_APPLICABLE,
    )

    objects = CustomUserManager()

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def can_access_teacher_workspace(self):
        return (
            self.role == self.Role.TEACHER
            and self.teacher_status == self.TeacherStatus.APPROVED
            and self.is_active
        )
