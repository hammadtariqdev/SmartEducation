from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from academics.models import Enrollment, Subject
from accounts.models import User


class AILearningViewTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="ai_teacher",
            email="teacher@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            username="ai_student",
            email="student@example.com",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )
        self.other_student = User.objects.create_user(
            username="other_student",
            email="other@example.com",
            password="TestPassword123!",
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

        self.url = reverse("academics:ai_learning")

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_teacher_is_redirected_from_ai_page(self):
        self.client.force_login(self.teacher)

        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            reverse("accounts:home"),
            fetch_redirect_response=False,
        )
    def test_student_can_open_ai_learning_page(self):
        self.client.force_login(self.student)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "AI Learning Assistant")
        self.assertContains(response, "Data Science")

    def test_student_only_sees_enrolled_subjects(self):
        other_subject = Subject.objects.create(
            name="Computer Science",
            code="CS101",
            teacher=self.teacher,
            is_active=True,
        )
        self.client.force_login(self.student)

        response = self.client.get(self.url)

        self.assertContains(response, "Data Science")
        self.assertNotContains(response, "Computer Science")

        self.assertEqual(
            list(response.context["subjects"]),
            [self.subject],
        )
        self.assertNotIn(other_subject, response.context["subjects"])

    @patch("academics.ai_views.generate_topic_explanation")
    def test_student_can_request_topic_explanation(self, mock_generate):
        mock_generate.return_value = "A linear regression explanation."
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "explanation",
                "topic": "Linear Regression",
                "difficulty": "beginner",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A linear regression explanation.")
        mock_generate.assert_called_once_with(
            self.student,
            self.subject,
            "Linear Regression",
            "beginner",
        )

    @patch("academics.ai_views.generate_study_plan")
    def test_student_can_request_study_plan(self, mock_generate):
        mock_generate.return_value = "Your seven-day study plan."
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "study_plan",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your seven-day study plan.")
        mock_generate.assert_called_once_with(
            self.student,
            self.subject,
        )

    @patch("academics.ai_views.generate_practice_questions")
    def test_student_can_request_practice_questions(self, mock_generate):
        mock_generate.return_value = "Practice question one."
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "practice",
                "topic": "Python Lists",
                "difficulty": "intermediate",
                "question_count": "5",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Practice question one.")
        mock_generate.assert_called_once_with(
            self.student,
            self.subject,
            "Python Lists",
            "intermediate",
            5,
        )

    def test_student_cannot_use_another_students_subject(self):
        other_subject = Subject.objects.create(
            name="Unenrolled Subject",
            code="UN101",
            teacher=self.teacher,
            is_active=True,
        )
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": other_subject.pk,
                "tool": "study_plan",
            },
        )

        self.assertEqual(response.status_code, 404)

    @patch("academics.ai_views.generate_topic_explanation")
    def test_ai_service_error_is_displayed(self, mock_generate):
        from academics.ai_services import AIServiceError

        mock_generate.side_effect = AIServiceError(
            "The AI service is temporarily unavailable."
        )
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "explanation",
                "topic": "Statistics",
                "difficulty": "beginner",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "The AI service is temporarily unavailable.",
        )

    def test_student_without_subjects_sees_empty_state(self):
        self.client.force_login(self.other_student)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No active subjects")
