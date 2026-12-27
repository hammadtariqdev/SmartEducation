import json
from unittest.mock import patch

from django.test import TestCase

from academics.agent_services import (
    _create_agent_plan,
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
        return json.dumps(
            {
                "summary": summary,
                "actions": actions,
            }
        )

    def create_agent_plan(self):
        return _create_agent_plan(
            self.student,
            self.subject,
            "Help me study.",
            "beginner",
            {},
        )

    @patch("academics.agent_services.generate_topic_explanation")
    @patch("academics.agent_services.recommend_study_resources")
    @patch("academics.agent_services.analyze_student_performance")
    @patch("academics.agent_services.generate_practice_questions")
    @patch("academics.agent_services.generate_study_plan")
    @patch("academics.agent_services._generate_response")
    def test_agent_executes_two_selected_tools(
        self,
        mock_response,
        mock_study_plan,
        mock_practice,
        mock_analysis,
        mock_resources,
        mock_explanation,
    ):
        mock_response.return_value = self.make_plan(
            [
                {
                    "tool": "practice_questions",
                    "topic": "Python loops",
                    "difficulty": "beginner",
                    "question_count": 5,
                },
                {
                    "tool": "topic_explanation",
                    "topic": "Iteration",
                    "difficulty": "intermediate",
                },
            ]
        )
        mock_analysis.return_value = {
            "summary": "Programming is a relative focus area.",
            "focus_subjects": [],
            "subjects": [],
        }
        mock_study_plan.return_value = "Roadmap and seven-day plan."
        mock_resources.return_value = "Curated resource catalogs."
        mock_practice.return_value = "Five practice questions."
        mock_explanation.return_value = "Iteration explanation."

        result = run_learning_agent(
            self.student,
            self.subject,
            "Prepare for my programming assessment.",
            consent_to_share_academic_data=True,
        )

        self.assertEqual(
            result["summary"],
            "The student needs revision.",
        )
        self.assertEqual(len(result["actions"]), 5)
        self.assertEqual(
            result["actions"][0]["tool"],
            "performance_analysis",
        )
        self.assertEqual(
            result["actions"][1]["result"],
            "Roadmap and seven-day plan.",
        )
        self.assertEqual(result["actions"][2]["tool"], "resource_recommendations")
        self.assertEqual(
            result["actions"][3]["result"],
            "Five practice questions.",
        )
        self.assertEqual(
            result["actions"][4]["result"],
            "Iteration explanation.",
        )

        mock_study_plan.assert_called_once_with(
            self.student,
            self.subject,
            goal="Prepare for my programming assessment.",
            learning_context=mock_analysis.return_value,
            consent_to_share_academic_data=True,
        )
        mock_analysis.assert_called_once_with(self.student)
        mock_resources.assert_called_once_with(self.subject, [])
        mock_practice.assert_called_once_with(
            self.student,
            self.subject,
            "Python loops",
            "beginner",
            5,
        )
        mock_explanation.assert_called_once_with(
            self.student,
            self.subject,
            "Iteration",
            "intermediate",
        )

    @patch("academics.agent_services.recommend_study_resources")
    @patch("academics.agent_services.analyze_student_performance")
    @patch("academics.agent_services.generate_study_plan")
    @patch("academics.agent_services.generate_topic_explanation")
    @patch("academics.agent_services._generate_response")
    def test_agent_can_execute_topic_explanation(
        self,
        mock_response,
        mock_explanation,
        mock_study_plan,
        mock_analysis,
        mock_resources,
    ):
        mock_response.return_value = self.make_plan(
            [
                {
                    "tool": "topic_explanation",
                    "topic": "Object-oriented programming",
                    "difficulty": "intermediate",
                },
            ]
        )
        mock_explanation.return_value = "Topic explanation."
        mock_study_plan.return_value = "Personalized roadmap."
        mock_analysis.return_value = {
            "summary": "No grades to compare.",
            "focus_subjects": [],
            "subjects": [],
        }
        mock_resources.return_value = "General learning resources."

        result = run_learning_agent(
            self.student,
            self.subject,
            "Explain object-oriented programming.",
            consent_to_share_academic_data=True,
        )

        self.assertEqual(
            result["actions"][-1]["result"],
            "Topic explanation.",
        )
        mock_explanation.assert_called_once_with(
            self.student,
            self.subject,
            "Object-oriented programming",
            "intermediate",
        )
        mock_study_plan.assert_called_once()
        mock_resources.assert_called_once()

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_unknown_tool(self, mock_response):
        mock_response.return_value = self.make_plan(
            [
                {"tool": "delete_academic_records"},
            ]
        )

        with self.assertRaisesMessage(
            AIServiceError,
            "unavailable tool",
        ):
            self.create_agent_plan()

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_more_than_two_actions(self, mock_response):
        mock_response.return_value = self.make_plan(
            [
                {
                    "tool": "topic_explanation",
                    "topic": "Python",
                },
                {
                    "tool": "practice_questions",
                    "topic": "Python",
                },
                {
                    "tool": "topic_explanation",
                    "topic": "Iteration",
                },
            ]
        )

        with self.assertRaisesMessage(
            AIServiceError,
            "no more than two",
        ):
            self.create_agent_plan()

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_invalid_json(self, mock_response):
        mock_response.return_value = "This is not JSON."

        with self.assertRaisesMessage(
            AIServiceError,
            "valid action plan",
        ):
            self.create_agent_plan()

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_invalid_question_count(self, mock_response):
        mock_response.return_value = self.make_plan(
            [
                {
                    "tool": "practice_questions",
                    "topic": "Python",
                    "question_count": 50,
                },
            ]
        )

        with self.assertRaisesMessage(
            AIServiceError,
            "invalid question count",
        ):
            self.create_agent_plan()

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_missing_topic(self, mock_response):
        mock_response.return_value = self.make_plan(
            [
                {"tool": "practice_questions"},
            ]
        )

        with self.assertRaisesMessage(
            AIServiceError,
            "valid topic",
        ):
            self.create_agent_plan()

    @patch("academics.agent_services._generate_response")
    def test_agent_rejects_invalid_difficulty(self, mock_response):
        mock_response.return_value = self.make_plan(
            [
                {
                    "tool": "topic_explanation",
                    "topic": "Python",
                    "difficulty": "expert",
                },
            ]
        )

        with self.assertRaisesMessage(
            AIServiceError,
            "invalid difficulty",
        ):
            self.create_agent_plan()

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

    @patch("academics.agent_services.analyze_student_performance")
    def test_agent_requires_consent_before_performance_analysis(self, mock_analysis):
        with self.assertRaisesMessage(AIServiceError, "Confirm sharing"):
            run_learning_agent(
                self.student,
                self.subject,
                "Help me study.",
            )

        mock_analysis.assert_not_called()

    @patch("academics.agent_services.recommend_study_resources")
    @patch("academics.agent_services.analyze_student_performance")
    @patch("academics.agent_services.generate_study_plan")
    @patch("academics.agent_services._generate_response")
    def test_agent_runs_required_tools_without_optional_actions(
        self,
        mock_response,
        mock_study_plan,
        mock_analysis,
        mock_resources,
    ):
        mock_response.return_value = self.make_plan([])
        mock_study_plan.return_value = "A goal-aware roadmap."
        mock_analysis.return_value = {
            "summary": "There are not enough grades to compare.",
            "focus_subjects": [],
            "subjects": [],
        }
        mock_resources.return_value = "Resource catalogs."

        result = run_learning_agent(
            self.student,
            self.subject,
            "Help me study.",
            consent_to_share_academic_data=True,
        )

        self.assertEqual(
            [action["tool"] for action in result["actions"]],
            [
                "performance_analysis",
                "study_plan",
                "resource_recommendations",
            ],
        )

    @patch("academics.agent_services.recommend_study_resources")
    @patch("academics.agent_services.generate_study_plan")
    @patch("academics.agent_services.analyze_student_performance")
    @patch(
        "academics.agent_services._generate_response",
        side_effect=AIServiceError("The AI provider is unavailable."),
    )
    def test_planner_and_roadmap_failures_preserve_local_results(
        self,
        mock_response,
        mock_analysis,
        mock_study_plan,
        mock_resources,
    ):
        mock_analysis.return_value = {
            "summary": "There is not enough evidence to compare subjects.",
            "focus_subjects": [],
            "subjects": [],
            "topic_level_data_available": False,
        }
        mock_study_plan.side_effect = AIServiceError("The AI provider is unavailable.")
        mock_resources.return_value = "Trusted resource catalogs."

        result = run_learning_agent(
            self.student,
            self.subject,
            "Prepare for an assessment.",
            consent_to_share_academic_data=True,
        )

        self.assertTrue(result["partial"])
        self.assertEqual(result["actions"][0]["status"], "completed")
        self.assertEqual(result["actions"][1]["status"], "unavailable")
        self.assertEqual(result["actions"][2]["status"], "completed")
        self.assertIn("could not be completed", result["summary"])
        mock_response.assert_called_once()
        mock_resources.assert_called_once()

    @patch("academics.agent_services.recommend_study_resources")
    @patch("academics.agent_services.analyze_student_performance")
    @patch("academics.agent_services.generate_study_plan")
    @patch("academics.agent_services.generate_practice_questions")
    @patch("academics.agent_services._generate_response")
    def test_optional_tool_failure_does_not_drop_completed_steps(
        self,
        mock_response,
        mock_practice,
        mock_study_plan,
        mock_analysis,
        mock_resources,
    ):
        mock_response.return_value = self.make_plan(
            [
                {
                    "tool": "practice_questions",
                    "topic": "Python loops",
                    "difficulty": "beginner",
                    "question_count": 5,
                },
            ]
        )
        mock_analysis.return_value = {
            "summary": "No weak subject can be identified yet.",
            "focus_subjects": [],
            "subjects": [],
            "topic_level_data_available": False,
        }
        mock_study_plan.return_value = "Personalized roadmap."
        mock_resources.return_value = "Trusted resource catalogs."
        mock_practice.side_effect = AIServiceError(
            "The AI provider is temporarily unavailable."
        )

        result = run_learning_agent(
            self.student,
            self.subject,
            "Prepare for an assessment.",
            consent_to_share_academic_data=True,
        )

        self.assertTrue(result["partial"])
        self.assertEqual(
            [action["status"] for action in result["actions"]],
            ["completed", "completed", "completed", "unavailable"],
        )
