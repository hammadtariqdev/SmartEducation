from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import User

User = get_user_model()


class AuthenticationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.password = "TestPassword123!"

        cls.student = User.objects.create_user(
            username="teststudent",
            email="student@example.com",
            password=cls.password,
            role=User.Role.STUDENT,
        )

    def test_login_page_loads(self):
        response = self.client.get(reverse("accounts:login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="username"')
        self.assertContains(response, 'name="password"')
        self.assertContains(response, 'name="remember"')
        self.assertContains(response, "csrfmiddlewaretoken")

    def test_valid_login_redirects_to_role_home(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "teststudent",
                "password": self.password,
            },
        )

        self.assertRedirects(
            response,
            reverse("accounts:home"),
            fetch_redirect_response=False,
        )
        self.assertEqual(
            int(self.client.session["_auth_user_id"]),
            self.student.pk,
        )

    def test_invalid_password_does_not_authenticate(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "teststudent",
                "password": "WrongPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please enter a correct")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_inactive_user_cannot_login(self):
        self.student.is_active = False
        self.student.save(update_fields=["is_active"])

        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "teststudent",
                "password": self.password,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_remember_me_disabled_uses_browser_session_expiry(self):
        self.client.post(
            reverse("accounts:login"),
            {
                "username": "teststudent",
                "password": self.password,
            },
        )

        self.assertTrue(self.client.session.get_expire_at_browser_close())

    def test_remember_me_enabled_uses_fourteen_day_expiry(self):
        self.client.post(
            reverse("accounts:login"),
            {
                "username": "teststudent",
                "password": self.password,
                "remember": "on",
            },
        )

        self.assertEqual(
            self.client.session.get_expiry_age(),
            60 * 60 * 24 * 14,
        )
        self.assertFalse(self.client.session.get_expire_at_browser_close())

    def test_logout_ends_authenticated_session(self):
        self.client.force_login(self.student)

        response = self.client.post(reverse("accounts:logout"))

        self.assertRedirects(
            response,
            reverse("accounts:login"),
            fetch_redirect_response=False,
        )
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_rejects_get_request(self):
        self.client.force_login(self.student)

        response = self.client.get(reverse("accounts:logout"))

        self.assertEqual(response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)

    def test_teacher_can_log_in_with_valid_credentials(self):
        teacher = User.objects.create_user(
            username="teacher_login_test",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )

        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "teacher_login_test",
                "password": "TestPassword123!",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:home"))
        self.assertEqual(
            int(self.client.session["_auth_user_id"]),
            teacher.pk,
        )

        response = self.client.get("{}".format(reverse("accounts:home")))

        self.assertRedirects(
            response,
            reverse("accounts:teacher_workspace"),
        )
