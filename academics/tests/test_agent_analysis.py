from decimal import Decimal

from django.test import TestCase

from academics.agent_services import (
    analyze_student_performance,
    recommend_study_resources,
)
from academics.models import AcademicRecord, Assessment, Enrollment, Subject
from accounts.models import User


class AgentPerformanceAnalysisTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="analysis_teacher",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )
        self.student = User.objects.create_user(
            username="analysis_student",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )
        self.programming = Subject.objects.create(
            name="Programming",
            code="ANL101",
            teacher=self.teacher,
        )
        self.mathematics = Subject.objects.create(
            name="Mathematics",
            code="ANL102",
            teacher=self.teacher,
        )
        Enrollment.objects.create(student=self.student, subject=self.programming)
        Enrollment.objects.create(student=self.student, subject=self.mathematics)

    def add_result(self, subject, title, marks):
        assessment = Assessment.objects.create(
            subject=subject,
            title=title,
            assessment_type=Assessment.AssessmentType.QUIZ,
            total_marks=Decimal("20"),
            created_by=self.teacher,
        )
        AcademicRecord.objects.create(
            assessment=assessment,
            student=self.student,
            marks_obtained=Decimal(marks),
        )

    def test_identifies_relative_focus_subject_without_inventing_topics(self):
        self.add_result(self.programming, "Programming quiz", "10")
        self.add_result(self.programming, "Programming assignment", "10")
        self.add_result(self.mathematics, "Mathematics quiz", "18")
        self.add_result(self.mathematics, "Mathematics assignment", "18")

        analysis = analyze_student_performance(self.student)

        self.assertEqual(
            [item["name"] for item in analysis["focus_subjects"]],
            ["Programming"],
        )
        self.assertIn("not an at-risk classification", analysis["summary"])
        self.assertIn("specific weak topics cannot be identified", analysis["summary"])
        self.assertFalse(analysis["topic_level_data_available"])

    def test_no_grades_are_reported_as_insufficient_evidence(self):
        analysis = analyze_student_performance(self.student)

        self.assertEqual(analysis["focus_subjects"], [])
        self.assertIn("not enough evidence", analysis["summary"])

    def test_one_assessment_per_subject_is_not_enough_to_compare(self):
        self.add_result(self.programming, "Programming quiz", "2")
        self.add_result(self.mathematics, "Mathematics quiz", "18")

        analysis = analyze_student_performance(self.student)

        self.assertEqual(analysis["focus_subjects"], [])
        self.assertIn("at least 2 graded assessments", analysis["summary"])
        self.assertEqual(
            len(analysis["insufficient_evidence_subjects"]),
            2,
        )

    def test_resources_are_linked_and_include_the_focus_subject(self):
        resources = recommend_study_resources(
            self.programming,
            [{"name": "Programming"}],
        )

        self.assertIn("Programming", resources)
        self.assertIn("https://www.khanacademy.org/", resources)
        self.assertIn("https://openstax.org/subjects", resources)
        self.assertIn("https://ocw.mit.edu/", resources)
