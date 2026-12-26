from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from django.test import TestCase, override_settings

from academics.ai_services import (
    AIServiceError,
    generate_practice_questions,
    generate_study_plan,
    generate_topic_explanation,
)
from academics.models import AcademicRecord, Assessment, Enrollment, Subject
from accounts.models import User


@override_settings(GROQ_API_KEY="test-key", GROQ_MODEL="openai/gpt-oss-20b")
class AIServicesTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="TCH-AI001",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )

        self.student = User.objects.create_user(
            username="STD-AI001",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        self.other_student = User.objects.create_user(
            username="STD-AI002",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        self.subject = Subject.objects.create(
            name="Programming",
            code="CS101",
            teacher=self.teacher,
        )

        Enrollment.objects.create(
            student=self.student,
            subject=self.subject,
        )

    def mock_groq_response(self, content="Generated educational content"):
        response = MagicMock()
        response.choices = [
            SimpleNamespace(
                message=SimpleNamespace(content=content)
            )
        ]
        return response

    @patch("academics.ai_services.Groq")
    def test_topic_explanation_uses_groq(self, mock_groq):
        mock_groq.return_value.chat.completions.create.return_value = (
            self.mock_groq_response()
        )

        result = generate_topic_explanation(
            self.student,
            self.subject,
            "Python loops",
        )

        self.assertEqual(result, "Generated educational content")
        mock_groq.assert_called_once()

        call_args = (
            mock_groq.return_value.chat.completions.create.call_args
        )
        prompt = call_args.kwargs["messages"][1]["content"]

        self.assertIn("Python loops", prompt)
        self.assertIn("Programming", prompt)

    @patch("academics.ai_services.Groq")
    def test_study_plan_uses_only_selected_student_results(self, mock_groq):
        assessment = Assessment.objects.create(
            subject=self.subject,
            title="Python Quiz",
            assessment_type=Assessment.AssessmentType.QUIZ,
            total_marks=Decimal("20"),
            created_by=self.teacher,
        )

        AcademicRecord.objects.create(
            assessment=assessment,
            student=self.student,
            marks_obtained=Decimal("15"),
            feedback="Good understanding.",
        )

        AcademicRecord.objects.create(
            assessment=assessment,
            student=self.other_student,
            marks_obtained=Decimal("2"),
            feedback="Needs improvement.",
        )

        mock_groq.return_value.chat.completions.create.return_value = (
            self.mock_groq_response("Your study plan")
        )

        result = generate_study_plan(self.student, self.subject)

        self.assertEqual(result, "Your study plan")

        call_args = (
            mock_groq.return_value.chat.completions.create.call_args
        )
        prompt = call_args.kwargs["messages"][1]["content"]

        self.assertIn("Good understanding.", prompt)
        self.assertNotIn("Needs improvement.", prompt)
        self.assertNotIn(self.other_student.username, prompt)

    @patch("academics.ai_services.Groq")
    def test_practice_questions_uses_requested_topic(self, mock_groq):
        mock_groq.return_value.chat.completions.create.return_value = (
            self.mock_groq_response("Five practice questions")
        )

        result = generate_practice_questions(
            self.student,
            self.subject,
            "Object-oriented programming",
            difficulty="intermediate",
            question_count=5,
        )

        self.assertEqual(result, "Five practice questions")

        call_args = (
            mock_groq.return_value.chat.completions.create.call_args
        )
        prompt = call_args.kwargs["messages"][1]["content"]

        self.assertIn("Object-oriented programming", prompt)
        self.assertIn("intermediate", prompt)
        self.assertIn("5", prompt)

    def test_student_cannot_use_another_students_subject(self):
        with self.assertRaises(AIServiceError):
            generate_topic_explanation(
                self.other_student,
                self.subject,
                "Python",
            )

    def test_inactive_subject_cannot_use_ai(self):
        self.subject.is_active = False
        self.subject.save(update_fields=["is_active"])

        with self.assertRaises(AIServiceError):
            generate_topic_explanation(
                self.student,
                self.subject,
                "Python",
            )

    def test_invalid_topic_is_rejected(self):
        with self.assertRaises(AIServiceError):
            generate_topic_explanation(
                self.student,
                self.subject,
                "   ",
            )

    def test_invalid_difficulty_is_rejected(self):
        with self.assertRaises(AIServiceError):
            generate_practice_questions(
                self.student,
                self.subject,
                "Python",
                difficulty="expert",
            )

    def test_invalid_question_count_is_rejected(self):
        with self.assertRaises(AIServiceError):
            generate_practice_questions(
                self.student,
                self.subject,
                "Python",
                question_count=50,
            )

    @override_settings(GROQ_API_KEY="")
    def test_missing_api_key_returns_clear_error(self):
        with self.assertRaisesMessage(
            AIServiceError,
            "AI service is not configured",
        ):
            generate_topic_explanation(
                self.student,
                self.subject,
                "Python",
            )

    @patch("academics.ai_services.Groq")
    def test_groq_failure_returns_safe_error(self, mock_groq):
        from groq import APIConnectionError

        mock_groq.return_value.chat.completions.create.side_effect = (
            APIConnectionError(request=MagicMock())
        )

        with self.assertRaisesMessage(
            AIServiceError,
            "temporarily unavailable",
        ):
            generate_topic_explanation(
                self.student,
                self.subject,
                "Python",
            )
