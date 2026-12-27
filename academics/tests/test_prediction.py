from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from academics.prediction_services import (
    PredictionServiceError,
    predict_final_grade,
)
from accounts.models import User


class ResearchPredictionServiceTests(TestCase):
    def test_saved_random_forest_and_pytorch_models_load_and_predict(self):
        result = predict_final_grade(12, 14)

        self.assertEqual(
            set(result),
            {"random_forest", "deep_learning", "performance_category"},
        )
        for model_name in ("random_forest", "deep_learning"):
            prediction = result[model_name]
            self.assertGreaterEqual(prediction, 0)
            self.assertLessEqual(prediction, 20)
        self.assertIn(
            result["performance_category"],
            {"Lower (0-9)", "Middle (10-14)", "Higher (15-20)"},
        )

    def test_service_rejects_grades_outside_the_model_range(self):
        for grades in ((-1, 10), (10, 21), ("grade", 10), (12.5, 10)):
            with self.subTest(grades=grades):
                with self.assertRaises(PredictionServiceError):
                    predict_final_grade(*grades)


class ResearchPredictionViewTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username="prediction_student",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )
        self.teacher = User.objects.create_user(
            username="prediction_teacher",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )
        self.pending_teacher = User.objects.create_user(
            username="prediction_pending_teacher",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.PENDING,
        )
        self.admin = User.objects.create_user(
            username="prediction_admin",
            password="TestPassword123!",
            role=User.Role.ADMIN,
        )
        self.url = reverse("academics:research_prediction")

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )

    def test_student_can_submit_and_see_both_predictions(self):
        self.client.force_login(self.student)

        response = self.client.post(self.url, {"g1": "12", "g2": "14"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Research-only results")
        self.assertContains(response, "Estimated final Mathematics grade")
        self.assertContains(response, "Random Forest")
        self.assertContains(response, "PyTorch neural network")
        self.assertContains(response, "Research performance category")

    def test_student_dashboard_links_to_the_research_demo(self):
        self.client.force_login(self.student)

        response = self.client.get(reverse("accounts:student_dashboard"))

        self.assertContains(response, self.url)

    def test_approved_teacher_can_open_demo_from_workspace(self):
        self.client.force_login(self.teacher)

        workspace = self.client.get(reverse("accounts:teacher_workspace"))
        response = self.client.get(self.url)

        self.assertContains(workspace, self.url)
        self.assertEqual(response.status_code, 200)

    def test_pending_teacher_and_application_admin_are_denied(self):
        for user in (self.pending_teacher, self.admin):
            with self.subTest(user=user.username):
                self.client.force_login(user)
                response = self.client.get(self.url, follow=False)

                self.assertRedirects(
                    response,
                    reverse("accounts:home"),
                    fetch_redirect_response=False,
                )

    def test_invalid_grade_does_not_run_model_inference(self):
        self.client.force_login(self.student)

        with patch("academics.prediction_views.predict_final_grade") as predict:
            response = self.client.post(
                self.url,
                {"g1": "21", "g2": "14"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ensure this value is less than or equal to 20")
        self.assertIsNone(response.context["result"])
        predict.assert_not_called()
