import json
from unittest.mock import patch

from django.test import TestCase

from academics.agent_services import (
    run_learning_agent,
)
from academics.ai_services import AIServiceError
from academics.models import Enrollment, Subject
from accounts.models import User


class AgentServicesTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="TCH-AG001",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )
        self.student = User.objects.create_user(
            username="STD-AG001",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )
        self.other_student = User.objects.create_user(
            username="STD-AG002",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        self.subject = Subject.objects.create(
            name="Programming",
            code="AG101",
            teacher=self.teacher,
        )

        Enrollment.objects.create(
            student=self.student,
            subject=self.subject,
        )

    def make_plan(self, actions, summary="The student needs revision."):
        return json.dumps({
            "summary": summary,
            "actions": actions,
        })

    @patch("academics.agent_services.generate_practice_questions")
    @patch("academics.agent_services.generate_study_plan")
    @patch("academics.agent_services._generate_response")
    def test_agent_executes_two_selected_tools(
        self,
        mock_response,
        mock_study_plan,
        mock_practice,
    ):
        mock_response.return_value = self.make_plan([
            {"tool": "study_plan"},
            {
                "tool": "practice_questions",
                "topic": "Python loops",
                "difficulty": "beginner",
                "question_count": 5,
            },
        ])
        mock_study_plan.return_value = "Seven-day study plan."
        mock_practice.return_value = "Five practice questions."

        result = run_learning_agent(
            self.student,
            self.subject,
            "Prepare for my programming assessment.",
        )

        self.assertEqual(
            result["summary"],
            "The student needs revision.",
        )
        self.assertEqual(len(result["actions"]), 2)
        self.assertEqual(
            result["actions"][0]["result"],
            "Seven-day study plan.",
        )
        self.assertEqual(
            result["actions"][1]["result"],
            "Five practice questions.",
        )

        mock_study_plan.assert_called_once_with(
            self.student,
            self.subject,
        )
        mock_practice.assert_called_once_with(
            self.student,
            self.subject,
            "Python loops",
            "beginner",
            5,
        )

    @patch("academics.agent_services.generate_topic_explanation")
    @patch("academics.agent_services._generate_response")
    def test_agent_can_execute_topic_explanation(
        self,
        mock_response,
        mock_explanation,
    ):
        mock_response.return_value = self.make_plan([
            {
                "tool": "topic_explanation",
                "topic": "Object-oriented programming",
                "difficulty": "intermediate",
            },
        ])
        mock_explanation.return_value = "Topic explanation."

        result = run_learning_agent(
            self.student,
            self.subject,
            "Explain object-oriented programming.",
        )

        self.assertEqual(
            result["actions"][0]["result"],
            "Topic explanation.",
        )
        mock_explanation.assert_called_once_with(
            self.student,
            self.subject,
            "Object-oriented programming",
            "intermediate",
        )

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_unknown_tool(self, mock_response):
        mock_response.return_value = self.make_plan([
            {"tool": "delete_academic_records"},
        ])

        with self.assertRaisesMessage(
            AIServiceError,
            "unavailable tool",
        ):
            run_learning_agent(
                self.student,
                self.subject,
                "Help me study.",
            )

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_more_than_two_actions(self, mock_response):
        mock_response.return_value = self.make_plan([
            {"tool": "study_plan"},
            {
                "tool": "topic_explanation",
                "topic": "Python",
            },
            {
                "tool": "practice_questions",
                "topic": "Python",
            },
        ])

        with self.assertRaisesMessage(
            AIServiceError,
            "between one and two actions",
        ):
            run_learning_agent(
                self.student,
                self.subject,
                "Help me study.",
            )

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_invalid_json(self, mock_response):
        mock_response.return_value = "This is not JSON."

        with self.assertRaisesMessage(
            AIServiceError,
            "valid action plan",
        ):
            run_learning_agent(
                self.student,
                self.subject,
                "Help me study.",
            )

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_invalid_question_count(self, mock_response):
        mock_response.return_value = self.make_plan([
            {
                "tool": "practice_questions",
                "topic": "Python",
                "question_count": 50,
            },
        ])

        with self.assertRaisesMessage(
            AIServiceError,
            "invalid question count",
        ):
            run_learning_agent(
                self.student,
                self.subject,
                "Help me study.",
            )

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_missing_topic(self, mock_response):
        mock_response.return_value = self.make_plan([
            {"tool": "practice_questions"},
        ])

        with self.assertRaisesMessage(
            AIServiceError,
            "valid topic",
        ):
            run_learning_agent(
                self.student,
                self.subject,
                "Help me study.",
            )

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_invalid_difficulty(self, mock_response):
        mock_response.return_value = self.make_plan([
            {
                "tool": "topic_explanation",
                "topic": "Python",
                "difficulty": "expert",
            },
        ])

        with self.assertRaisesMessage(
            AIServiceError,
            "invalid difficulty",
        ):
            run_learning_agent(
                self.student,
                self.subject,
                "Help me study.",
            )

    def test_agent_rejects_unenrolled_student(self):
        with self.assertRaises(AIServiceError):
            run_learning_agent(
                self.other_student,
                self.subject,
                "Help me study.",
            )

    def test_agent_rejects_empty_goal(self):
        with self.assertRaisesMessage(
            AIServiceError,
            "1 to 500 characters",
        ):
            run_learning_agent(
                self.student,
                self.subject,
                "   ",
            )

    def test_agent_rejects_invalid_difficulty_preference(self):
        with self.assertRaisesMessage(
            AIServiceError,
            "valid difficulty",
        ):
            run_learning_agent(
                self.student,
                self.subject,
                "Help me study.",
                difficulty="expert",
            )

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_empty_action_list(self, mock_response):
        mock_response.return_value = self.make_plan([])

        with self.assertRaisesMessage(
            AIServiceError,
            "between one and two actions",
        ):
            run_learning_agent(
                self.student,
                self.subject,
                "Help me study.",
            )
