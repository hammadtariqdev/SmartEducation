
from decimal import Decimal

from django.test import TestCase

from academics.models import AcademicRecord, Assessment, Enrollment, Subject
from academics.services import get_student_performance, get_teacher_performance
from accounts.models import User


class PerformanceServiceTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="TCH-PERF001",
            email="teacher@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )
        self.other_teacher = User.objects.create_user(
            username="TCH-PERF002",
            email="other@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )
        self.student = User.objects.create_user(
            username="STD-PERF001",
            email="student@example.com",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )
        self.other_student = User.objects.create_user(
            username="STD-PERF002",
            email="otherstudent@example.com",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        self.subject = Subject.objects.create(
            name="Programming",
            code="CS101",
            teacher=self.teacher,
        )
        self.second_subject = Subject.objects.create(
            name="Databases",
            code="DB101",
            teacher=self.teacher,
        )
        self.other_subject = Subject.objects.create(
            name="Mathematics",
            code="MTH101",
            teacher=self.other_teacher,
        )

    def deactivate_default_subjects(self):
        Subject.objects.filter(
            teacher=self.teacher,
        ).update(is_active=False)

    def create_assessment(self, subject, title, total_marks):
        return Assessment.objects.create(
            subject=subject,
            title=title,
            assessment_type=Assessment.AssessmentType.QUIZ,
            total_marks=Decimal(str(total_marks)),
            created_by=subject.teacher,
        )

    def create_enrollment(self, student, subject):
        return Enrollment.objects.create(
            student=student,
            subject=subject,
        )

    def create_record(self, assessment, student, marks):
        return AcademicRecord.objects.create(
            assessment=assessment,
            student=student,
            marks_obtained=Decimal(str(marks)),
        )

    def test_student_performance_calculates_weighted_percentages(self):
        self.create_enrollment(self.student, self.subject)
        self.create_enrollment(self.student, self.second_subject)

        programming_quiz = self.create_assessment(
            self.subject,
            "Programming Quiz",
            20,
        )
        programming_assignment = self.create_assessment(
            self.subject,
            "Programming Assignment",
            10,
        )
        database_quiz = self.create_assessment(
            self.second_subject,
            "Database Quiz",
            50,
        )

        self.create_record(programming_quiz, self.student, 15)
        self.create_record(programming_assignment, self.student, 5)
        self.create_record(database_quiz, self.student, 40)

        # Another student's result must not affect this student's dashboard.
        self.create_enrollment(self.other_student, self.subject)
        self.create_record(programming_quiz, self.other_student, 20)

        context = get_student_performance(self.student)

        self.assertEqual(context["overall_percentage"], 75.0)
        self.assertEqual(context["completed_assessments"], 3)
        self.assertEqual(context["pending_assessments"], 0)

        programming = next(
            item for item in context["subjects"]
            if item["subject"] == self.subject
        )
        databases = next(
            item for item in context["subjects"]
            if item["subject"] == self.second_subject
        )

        self.assertEqual(programming["percentage"], 66.7)
        self.assertEqual(programming["assessment_count"], 2)
        self.assertEqual(databases["percentage"], 80.0)

    def test_student_without_results_has_no_percentage(self):
        self.create_enrollment(self.student, self.subject)
        self.create_assessment(self.subject, "Pending Quiz", 20)

        context = get_student_performance(self.student)

        self.assertIsNone(context["overall_percentage"])
        self.assertEqual(context["completed_assessments"], 0)
        self.assertEqual(context["pending_assessments"], 1)
        self.assertEqual(context["recent_records"], [])

        self.assertIsNone(context["subjects"][0]["percentage"])
        self.assertEqual(context["subjects"][0]["assessment_count"], 0)

    def test_teacher_performance_only_includes_own_active_subjects(self):
        self.create_enrollment(self.student, self.subject)
        self.create_enrollment(self.other_student, self.subject)

        programming_quiz = self.create_assessment(
            self.subject,
            "Programming Quiz",
            20,
        )
        self.create_record(programming_quiz, self.student, 15)

        other_quiz = self.create_assessment(
            self.other_subject,
            "Mathematics Quiz",
            10,
        )
        self.create_enrollment(self.other_student, self.other_subject)
        self.create_record(other_quiz, self.other_student, 10)

        inactive_subject = Subject.objects.create(
            name="Inactive Subject",
            code="CS102",
            teacher=self.teacher,
            is_active=False,
        )
        self.create_enrollment(self.other_student, inactive_subject)

        self.deactivate_default_subjects()
        self.subject.is_active = True
        self.subject.save(update_fields=["is_active"])

        context = get_teacher_performance(self.teacher)

        self.assertEqual(context["subject_count"], 1)
        self.assertEqual(context["student_count"], 2)
        self.assertEqual(context["assessment_count"], 1)
        self.assertEqual(context["graded_record_count"], 1)

        self.assertEqual(
            [item["subject"] for item in context["subject_analytics"]],
            [self.subject],
        )
        self.assertNotIn(
            self.other_subject,
            context["subjects"],
        )
        self.assertNotIn(
            inactive_subject,
            context["subjects"],
        )

    def test_teacher_performance_calculates_class_and_subject_results(self):
        self.create_enrollment(self.student, self.subject)
        self.create_enrollment(self.other_student, self.subject)
        self.create_enrollment(self.student, self.second_subject)

        first_quiz = self.create_assessment(
            self.subject,
            "Programming Quiz",
            20,
        )
        second_quiz = self.create_assessment(
            self.subject,
            "Programming Assignment",
            10,
        )
        self.create_assessment(
            self.second_subject,
            "Database Quiz",
            50,
        )

        self.create_record(first_quiz, self.student, 15)
        self.create_record(second_quiz, self.student, 5)

        context = get_teacher_performance(self.teacher)

        # 20 marks obtained out of 30 possible.
        self.assertEqual(context["overall_percentage"], 66.7)
        self.assertEqual(context["graded_record_count"], 2)
        self.assertEqual(context["student_count"], 2)
        self.assertEqual(context["students_without_results"], 1)

        programming = next(
            item for item in context["subject_analytics"]
            if item["subject"] == self.subject
        )
        databases = next(
            item for item in context["subject_analytics"]
            if item["subject"] == self.second_subject
        )

        self.assertEqual(programming["percentage"], 66.7)
        self.assertEqual(programming["graded_record_count"], 2)
        self.assertEqual(programming["students_without_results"], 1)

        self.assertIsNone(databases["percentage"])
        self.assertEqual(databases["graded_record_count"], 0)
        self.assertEqual(databases["students_without_results"], 1)

    def test_teacher_with_no_results_gets_empty_performance_values(self):
        self.create_enrollment(self.student, self.subject)
        self.create_assessment(self.subject, "Pending Quiz", 20)

        self.deactivate_default_subjects()
        self.subject.is_active = True
        self.subject.save(update_fields=["is_active"])

        context = get_teacher_performance(self.teacher)

        self.assertEqual(context["subject_count"], 1)
        self.assertEqual(context["student_count"], 1)
        self.assertEqual(context["assessment_count"], 1)
        self.assertEqual(context["graded_record_count"], 0)
        self.assertIsNone(context["overall_percentage"])
        self.assertEqual(context["students_without_results"], 1)

        analytics = context["subject_analytics"][0]

        self.assertIsNone(analytics["percentage"])
        self.assertEqual(analytics["graded_record_count"], 0)
        self.assertEqual(analytics["students_without_results"], 1)

    def test_teacher_with_no_subjects_gets_empty_analytics(self):
        self.deactivate_default_subjects()

        context = get_teacher_performance(self.teacher)

        self.assertEqual(context["subjects"], [])
        self.assertEqual(context["subject_analytics"], [])
        self.assertEqual(context["subject_count"], 0)
        self.assertEqual(context["student_count"], 0)
        self.assertEqual(context["assessment_count"], 0)
        self.assertEqual(context["graded_record_count"], 0)
        self.assertIsNone(context["overall_percentage"])
        self.assertEqual(context["students_without_results"], 0)
