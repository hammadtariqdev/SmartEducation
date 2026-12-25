from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from academics.models import Subject


class SubjectManagementTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="TCH-TEST001",
            email="teacher@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )

        self.other_teacher = User.objects.create_user(
            username="TCH-TEST002",
            email="other@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )

        self.student = User.objects.create_user(
            username="STD-TEST001",
            email="student@example.com",
            password="TestPassword123!",
            role=User.Role.STUDENT,
            teacher_status=User.TeacherStatus.NOT_APPLICABLE,
        )

        self.create_url = reverse("academics:subject_create")

        self.client.force_login(self.teacher)

    def test_approved_teacher_can_create_subject(self):
        response = self.client.post(
            self.create_url,
            {
                "name": "Introduction to Programming",
                "code": "cs101",
                "description": "Programming fundamentals.",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:teacher_workspace"))
        subject = Subject.objects.get(code="CS101")

        self.assertEqual(subject.teacher, self.teacher)
        self.assertEqual(subject.name, "Introduction to Programming")
        self.assertTrue(subject.is_active)

    def test_subject_owner_is_not_taken_from_submitted_data(self):
        response = self.client.post(
            self.create_url,
            {
                "name": "Database Systems",
                "code": "DB101",
                "description": "",
                "teacher": self.other_teacher.pk,
            },
        )

        self.assertEqual(response.status_code, 302)

        subject = Subject.objects.get(code="DB101")
        self.assertEqual(subject.teacher, self.teacher)

    def test_duplicate_subject_code_is_rejected_case_insensitively(self):
        Subject.objects.create(
            name="Existing Subject",
            code="CS101",
            teacher=self.teacher,
        )

        response = self.client.post(
            self.create_url,
            {
                "name": "Another Subject",
                "code": "cs101",
                "description": "",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists")
        self.assertEqual(Subject.objects.filter(code__iexact="CS101").count(), 1)

    def test_student_cannot_create_subject(self):
        self.client.force_login(self.student)

        response = self.client.post(
            self.create_url,
            {
                "name": "Unauthorized Subject",
                "code": "UN101",
                "description": "",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:home"))
        self.assertFalse(Subject.objects.filter(code="UN101").exists())

    def test_pending_teacher_cannot_create_subject(self):
        pending_teacher = User.objects.create_user(
            username="TCH-PENDING",
            email="pending@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.PENDING,
        )

        self.client.force_login(pending_teacher)

        response = self.client.post(
            self.create_url,
            {
                "name": "Unauthorized Subject",
                "code": "UN102",
                "description": "",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:home"))
        self.assertFalse(Subject.objects.filter(code="UN102").exists())

    def test_teacher_can_deactivate_own_subject(self):
        subject = Subject.objects.create(
            name="Programming",
            code="CS101",
            teacher=self.teacher,
        )

        response = self.client.post(
            reverse("academics:subject_deactivate", args=[subject.pk]),
        )

        self.assertRedirects(
            response,
            reverse("accounts:teacher_workspace"),
        )

        subject.refresh_from_db()
        self.assertFalse(subject.is_active)

        # Deactivation preserves the database record.
        self.assertTrue(
            Subject.objects.filter(pk=subject.pk).exists()
        )

    def test_teacher_cannot_deactivate_another_teachers_subject(self):
        subject = Subject.objects.create(
            name="Other Teacher Subject",
            code="OT101",
            teacher=self.other_teacher,
        )

        response = self.client.post(
            reverse("academics:subject_deactivate", args=[subject.pk]),
        )

        self.assertEqual(response.status_code, 404)

        subject.refresh_from_db()
        self.assertTrue(subject.is_active)

    def test_deactivation_requires_post(self):
        subject = Subject.objects.create(
            name="Programming",
            code="CS101",
            teacher=self.teacher,
        )

        response = self.client.get(
            reverse("academics:subject_deactivate", args=[subject.pk]),
        )

        self.assertEqual(response.status_code, 405)

