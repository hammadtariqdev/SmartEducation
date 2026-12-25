from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from academics.models import AcademicRecord, Assessment, Enrollment, Subject
from accounts.models import User


class AssessmentWorkflowTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="TCH-ASSESS001",
            email="teacher@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )
        self.other_teacher = User.objects.create_user(
            username="TCH-ASSESS002",
            email="other@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )
        self.pending_teacher = User.objects.create_user(
            username="TCH-ASSESS003",
            email="pending@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.PENDING,
        )
        self.student = User.objects.create_user(
            username="STD-ASSESS001",
            email="student@example.com",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )
        self.other_student = User.objects.create_user(
            username="STD-ASSESS002",
            email="otherstudent@example.com",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        self.subject = Subject.objects.create(
            name="Programming",
            code="CS101",
            teacher=self.teacher,
        )
        self.other_subject = Subject.objects.create(
            name="Databases",
            code="DB101",
            teacher=self.other_teacher,
        )
        self.assessment = Assessment.objects.create(
            subject=self.subject,
            title="Python Quiz",
            assessment_type=Assessment.AssessmentType.QUIZ,
            total_marks=Decimal("20.00"),
            created_by=self.teacher,
        )

        Enrollment.objects.create(
            student=self.student,
            subject=self.subject,
        )

        self.assessments_url = reverse(
            "academics:subject_assessments",
            args=[self.subject.pk],
        )
        self.detail_url = reverse(
            "academics:assessment_detail",
            args=[self.assessment.pk],
        )
        self.grade_url = reverse(
            "academics:assessment_grade",
            args=[self.assessment.pk, self.student.pk],
        )
        self.student_url = reverse("academics:student_assessments")

    def test_approved_teacher_can_create_assessment(self):
        self.client.force_login(self.teacher)

        response = self.client.post(
            self.assessments_url,
            {
                "title": "Midterm",
                "assessment_type": Assessment.AssessmentType.MIDTERM,
                "total_marks": "50",
                "due_date": "",
            },
        )

        self.assertRedirects(response, self.assessments_url)
        self.assertTrue(
            Assessment.objects.filter(
                subject=self.subject,
                title="Midterm",
                created_by=self.teacher,
            ).exists()
        )

    def test_teacher_cannot_manage_another_teachers_assessment(self):
        self.client.force_login(self.other_teacher)

        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, 404)

    def test_pending_teacher_cannot_create_assessment(self):
        self.client.force_login(self.pending_teacher)

        response = self.client.get(self.assessments_url)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:home"))

    def test_student_cannot_access_teacher_assessment_management(self):
        self.client.force_login(self.student)

        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:home"))

    def test_teacher_can_save_grade_for_enrolled_student(self):
        self.client.force_login(self.teacher)

        response = self.client.post(
            self.grade_url,
            {
                "marks_obtained": "17.50",
                "feedback": "Good work.",
            },
        )

        self.assertRedirects(response, self.detail_url)

        record = AcademicRecord.objects.get(
            assessment=self.assessment,
            student=self.student,
        )
        self.assertEqual(record.marks_obtained, Decimal("17.50"))
        self.assertEqual(record.feedback, "Good work.")
        self.assertEqual(record.graded_by, self.teacher)

    def test_teacher_can_update_existing_grade(self):
        record = AcademicRecord.objects.create(
            assessment=self.assessment,
            student=self.student,
            marks_obtained=Decimal("10"),
            graded_by=self.teacher,
        )
        self.client.force_login(self.teacher)

        self.client.post(
            self.grade_url,
            {
                "marks_obtained": "18",
                "feedback": "Improved.",
            },
        )

        record.refresh_from_db()
        self.assertEqual(record.marks_obtained, Decimal("18"))
        self.assertEqual(record.feedback, "Improved.")
        self.assertEqual(
            AcademicRecord.objects.filter(
                assessment=self.assessment,
                student=self.student,
            ).count(),
            1,
        )

    def test_marks_above_total_are_rejected(self):
        self.client.force_login(self.teacher)

        response = self.client.post(
            self.grade_url,
            {
                "marks_obtained": "21",
                "feedback": "",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            AcademicRecord.objects.filter(
                assessment=self.assessment,
                student=self.student,
            ).exists()
        )

    def test_teacher_cannot_grade_a_non_enrolled_student(self):
        self.client.force_login(self.teacher)

        response = self.client.post(
            reverse(
                "academics:assessment_grade",
                args=[self.assessment.pk, self.other_student.pk],
            ),
            {
                "marks_obtained": "10",
                "feedback": "",
            },
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(AcademicRecord.objects.exists())

    def test_student_sees_only_their_own_assessments_and_results(self):
        other_assessment = Assessment.objects.create(
            subject=self.other_subject,
            title="Private assessment",
            assessment_type=Assessment.AssessmentType.QUIZ,
            total_marks=10,
            created_by=self.other_teacher,
        )
        Enrollment.objects.create(
            student=self.other_student,
            subject=self.other_subject,
        )
        AcademicRecord.objects.create(
            assessment=self.assessment,
            student=self.student,
            marks_obtained=15,
            feedback="Your result.",
            graded_by=self.teacher,
        )
        AcademicRecord.objects.create(
            assessment=other_assessment,
            student=self.other_student,
            marks_obtained=8,
            feedback="Another student's private feedback.",
            graded_by=self.other_teacher,
        )

        self.client.force_login(self.student)
        response = self.client.get(self.student_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Quiz")
        self.assertContains(response, "Your result.")
        self.assertNotContains(response, "Private assessment")
        self.assertNotContains(
            response,
            "Another student's private feedback.",
        )

    def test_student_sees_ungraded_assessments_as_pending(self):
        self.client.force_login(self.student)

        response = self.client.get(self.student_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Quiz")
        self.assertContains(response, "Pending")

    def test_get_request_does_not_create_a_grade(self):
        self.client.force_login(self.teacher)

        response = self.client.get(self.grade_url)

        self.assertEqual(response.status_code, 405)
        self.assertFalse(AcademicRecord.objects.exists())
