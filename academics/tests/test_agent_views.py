from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from academics.ai_services import AIServiceError
from academics.models import Enrollment, Subject
from accounts.models import User


class AgentLearningViewTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="agent_teacher",
            email="agent_teacher@example.com",
            password="TestPass123!",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            username="agent_student",
            email="agent_student@example.com",
            password="TestPass123!",
            role=User.Role.STUDENT,
        )
        self.other_student = User.objects.create_user(
            username="other_student",
            email="other_student@example.com",
            password="TestPass123!",
            role=User.Role.STUDENT,
        )
        self.unenrolled_student = User.objects.create_user(
            username="unenrolled_student",
            email="unenrolled@example.com",
            password="TestPass123!",
            role=User.Role.STUDENT,
        )

        self.subject = Subject.objects.create(
            name="Data Science",
            code="DS101",
            teacher=self.teacher,
            is_active=True,
        )
        Enrollment.objects.create(
            student=self.student,
            subject=self.subject,
        )

        self.other_subject = Subject.objects.create(
            name="Mathematics",
            code="MTH101",
            teacher=self.teacher,
            is_active=True,
        )
        Enrollment.objects.create(
            student=self.other_student,
            subject=self.other_subject,
        )

        self.url = reverse("academics:agent_learning")

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )

    def test_teacher_cannot_access_agent_page(self):
        self.client.force_login(self.teacher)

        response = self.client.get(self.url, follow=False)

        self.assertRedirects(
            response,
            reverse("accounts:home"),
            fetch_redirect_response=False,
        )

    def test_student_sees_agent_page_and_enrolled_subject(self):
        self.client.force_login(self.student)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "AI Study Agent")
        self.assertContains(response, "Data Science")
        self.assertNotContains(response, "Mathematics")

    @patch("academics.agent_views.run_learning_agent")
    def test_student_can_submit_goal_and_see_agent_results(self, mock_agent):
        self.client.force_login(self.student)
        mock_agent.return_value = {
            "summary": "Your recent progress suggests more practice is useful.",
            "actions": [
                {
                    "tool": "practice_questions",
                    "topic": "Linear Regression",
                    "result": "Question 1: What does the slope represent?",
                },
                {
                    "tool": "study_plan",
                    "topic": "",
                    "result": "Day 1: Review the fundamentals.",
                },
            ],
        }

        response = self.client.post(
            self.url,
            {
                "subject": str(self.subject.pk),
                "goal": "Help me prepare for my upcoming assessment.",
                "difficulty": "beginner",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your agent's analysis")
        self.assertContains(response, "Your recent progress")
        self.assertContains(response, "Practice questions")
        self.assertContains(response, "Study plan")
        self.assertContains(response, "Linear Regression")

        mock_agent.assert_called_once_with(
            self.student,
            self.subject,
            "Help me prepare for my upcoming assessment.",
            "beginner",
        )

    def test_student_cannot_submit_unenrolled_subject(self):
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": str(self.other_subject.pk),
                "goal": "Help me prepare.",
                "difficulty": "beginner",
            },
        )

        self.assertEqual(response.status_code, 404)

    @patch(
        "academics.agent_views.run_learning_agent",
        side_effect=AIServiceError("The agent is temporarily unavailable."),
    )
    def test_agent_error_is_displayed_safely(self, mock_agent):
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": str(self.subject.pk),
                "goal": "Help me prepare.",
                "difficulty": "beginner",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The agent is temporarily unavailable.")
        mock_agent.assert_called_once()

    def test_student_without_enrollments_sees_empty_state(self):
        self.client.force_login(self.unenrolled_student)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No active subjects")
        self.assertNotContains(response, "Analyse and create my learning plan")
