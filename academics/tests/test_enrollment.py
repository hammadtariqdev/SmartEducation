from django.test import TestCase
from django.urls import reverse

from academics.models import Enrollment, Subject
from accounts.models import User


class StudentEnrollmentTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="TCH-ENROLL001",
            email="teacher@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )

        self.other_teacher = User.objects.create_user(
            username="TCH-ENROLL002",
            email="other@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )

        self.pending_teacher = User.objects.create_user(
            username="TCH-PENDING01",
            email="pending@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.PENDING,
        )

        self.student = User.objects.create_user(
            username="STD-ENROLL001",
            email="student@example.com",
            password="TestPassword123!",
            first_name="Test",
            last_name="Student",
            role=User.Role.STUDENT,
        )

        self.other_student = User.objects.create_user(
            username="STD-ENROLL002",
            email="otherstudent@example.com",
            password="TestPassword123!",
            first_name="Other",
            last_name="Student",
            role=User.Role.STUDENT,
        )

        self.subject = Subject.objects.create(
            name="Programming",
            code="CS101",
            teacher=self.teacher,
        )

        self.other_subject = Subject.objects.create(
            name="Database Systems",
            code="DB101",
            teacher=self.other_teacher,
        )

        self.enrollment_url = reverse(
            "academics:subject_enrollment",
            args=[self.subject.pk],
        )

        self.client.force_login(self.teacher)

    def enroll(self, platform_id):
        return self.client.post(
            self.enrollment_url,
            {"student_platform_id": platform_id},
        )

    def test_approved_teacher_can_enroll_student(self):
        response = self.enroll(self.student.username)

        self.assertRedirects(response, self.enrollment_url)

        self.assertTrue(
            Enrollment.objects.filter(
                student=self.student,
                subject=self.subject,
            ).exists()
        )

    def test_unknown_platform_id_is_rejected(self):
        response = self.enroll("STD-UNKNOWN123")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No active student account")
        self.assertEqual(Enrollment.objects.count(), 0)

    def test_teacher_id_cannot_be_enrolled_as_student(self):
        response = self.enroll(self.other_teacher.username)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No active student account")
        self.assertEqual(Enrollment.objects.count(), 0)

    def test_student_cannot_access_enrollment_management(self):
        self.client.force_login(self.student)

        response = self.client.get(self.enrollment_url)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:home"))

    def test_pending_teacher_cannot_access_enrollment_management(self):
        self.client.force_login(self.pending_teacher)

        response = self.client.get(self.enrollment_url)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:home"))

    def test_teacher_cannot_enroll_into_another_teachers_subject(self):
        other_url = reverse(
            "academics:subject_enrollment",
            args=[self.other_subject.pk],
        )

        response = self.client.post(
            other_url,
            {"student_platform_id": self.student.username},
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(Enrollment.objects.exists())

    def test_duplicate_enrollment_is_rejected(self):
        Enrollment.objects.create(
            student=self.student,
            subject=self.subject,
        )

        response = self.enroll(self.student.username)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already enrolled")
        self.assertEqual(
            Enrollment.objects.filter(
                student=self.student,
                subject=self.subject,
            ).count(),
            1,
        )

    def test_student_dashboard_only_displays_own_enrollments(self):
        Enrollment.objects.create(
            student=self.student,
            subject=self.subject,
        )
        Enrollment.objects.create(
            student=self.other_student,
            subject=self.other_subject,
        )

        self.client.force_login(self.student)

        response = self.client.get(reverse("accounts:student_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "CS101")
        self.assertNotContains(response, "DB101")

    def test_teacher_dashboard_only_displays_own_enrolled_students(self):
        Enrollment.objects.create(
            student=self.student,
            subject=self.subject,
        )
        Enrollment.objects.create(
            student=self.other_student,
            subject=self.other_subject,
        )

        response = self.client.get(reverse("accounts:teacher_workspace"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.student.username)
        self.assertNotContains(response, self.other_student.username)

    def test_enrollment_cannot_be_created_using_get(self):
        response = self.client.get(
            self.enrollment_url,
            {"student_platform_id": self.student.username},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Enrollment.objects.exists())
