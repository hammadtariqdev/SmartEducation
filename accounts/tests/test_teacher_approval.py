
from unittest.mock import Mock, patch

from django.contrib import admin
from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class TeacherApprovalAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.pending_teacher = User.objects.create_user(
            username="pending_teacher",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.PENDING,
        )

        cls.approved_teacher = User.objects.create_user(
            username="approved_teacher",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )

        cls.student = User.objects.create_user(
            username="approval_student",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

    def setUp(self):
        self.user_admin = admin.site._registry[User]

    def test_pending_teacher_can_be_approved(self):
        with patch.object(self.user_admin, "message_user"):
            self.user_admin.approve_teacher_applications(
                Mock(),
                User.objects.filter(pk=self.pending_teacher.pk),
            )

        self.pending_teacher.refresh_from_db()

        self.assertEqual(
            self.pending_teacher.teacher_status,
            User.TeacherStatus.APPROVED,
        )

    def test_pending_teacher_can_be_rejected(self):
        with patch.object(self.user_admin, "message_user"):
            self.user_admin.reject_teacher_applications(
                Mock(),
                User.objects.filter(pk=self.pending_teacher.pk),
            )

        self.pending_teacher.refresh_from_db()

        self.assertEqual(
            self.pending_teacher.teacher_status,
            User.TeacherStatus.REJECTED,
        )

    def test_approval_action_does_not_change_approved_teachers(self):
        with patch.object(self.user_admin, "message_user"):
            self.user_admin.approve_teacher_applications(
                Mock(),
                User.objects.filter(pk=self.approved_teacher.pk),
            )

        self.approved_teacher.refresh_from_db()

        self.assertEqual(
            self.approved_teacher.teacher_status,
            User.TeacherStatus.APPROVED,
        )

    def test_approval_action_does_not_change_students(self):
        with patch.object(self.user_admin, "message_user"):
            self.user_admin.approve_teacher_applications(
                Mock(),
                User.objects.filter(pk=self.student.pk),
            )

        self.student.refresh_from_db()

        self.assertEqual(
            self.student.teacher_status,
            User.TeacherStatus.NOT_APPLICABLE,
        )


class TeacherWorkspaceApprovalTests(TestCase):
    def test_pending_teacher_cannot_access_teacher_workspace(self):
        teacher = User.objects.create_user(
            username="pending_access",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.PENDING,
        )

        self.client.force_login(teacher)

        response = self.client.get(
            reverse("accounts:teacher_workspace")
        )

        self.assertRedirects(
            response,
            reverse("accounts:home"),
            fetch_redirect_response=False,
        )

        response = self.client.get(reverse("accounts:home"))

        self.assertRedirects(
            response,
            reverse("accounts:teacher_application_status"),
            fetch_redirect_response=False,
        )

        response = self.client.get(
            reverse("accounts:teacher_application_status")
        )

        self.assertEqual(response.status_code, 200)

    def test_rejected_teacher_cannot_access_teacher_workspace(self):
        teacher = User.objects.create_user(
            username="rejected_access",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.REJECTED,
        )

        self.client.force_login(teacher)

        response = self.client.get(
            reverse("accounts:teacher_workspace")
        )

        self.assertRedirects(
            response,
            reverse("accounts:home"),
            fetch_redirect_response=False,
        )

        response = self.client.get(
            reverse("accounts:teacher_application_status")
        )

        self.assertEqual(response.status_code, 200)
