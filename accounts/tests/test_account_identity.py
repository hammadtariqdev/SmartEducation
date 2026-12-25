
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from accounts.templatetags.account_tags import account_identity

User = get_user_model()


class AccountIdentityTagTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = User.objects.create_user(
            username="identity_student",
            password="TestPassword123!",
            first_name="Hammad",
            last_name="Khan",
            email="hammad@example.com",
            role=User.Role.STUDENT,
        )

    def test_returns_full_name_and_correct_initials(self):
        identity = account_identity(self.student)

        self.assertEqual(identity["display_name"], "Hammad Khan")
        self.assertEqual(identity["initials"], "HK")
        self.assertEqual(identity["role_label"], "Student")
        self.assertEqual(identity["username"], "identity_student")
        self.assertEqual(identity["email"], "hammad@example.com")

    def test_falls_back_to_username_when_full_name_is_missing(self):
        self.student.first_name = ""
        self.student.last_name = ""
        self.student.save(update_fields=["first_name", "last_name"])

        identity = account_identity(self.student)

        self.assertEqual(identity["display_name"], "identity_student")
        self.assertEqual(identity["initials"], "I")

    def test_returns_empty_identity_for_anonymous_user(self):
        identity = account_identity(None)

        self.assertEqual(
            identity,
            {
                "display_name": "",
                "initials": "",
                "role_label": "",
                "username": "",
                "email": "",
            },
        )


class AccountIdentityTemplateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = User.objects.create_user(
            username="identity_student",
            password="TestPassword123!",
            first_name="Hammad",
            last_name="Khan",
            email="hammad@example.com",
            role=User.Role.STUDENT,
        )

    def test_sidebar_displays_authenticated_user_identity(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("accounts:student_dashboard")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hammad Khan")
        self.assertContains(response, "Student")
        self.assertContains(response, "HK")

    def test_account_menu_displays_user_details(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("accounts:student_dashboard")
        )

        self.assertContains(response, "Hammad Khan")
        self.assertContains(response, "identity_student")
        self.assertContains(response, "hammad@example.com")

    def test_student_dashboard_uses_authenticated_user_name(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("accounts:student_dashboard")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Welcome back, Hammad Khan")

    def test_anonymous_login_page_does_not_display_private_identity(self):
        response = self.client.get(reverse("accounts:login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sign in")
        self.assertNotContains(response, "identity_student")
        self.assertNotContains(response, "hammad@example.com")

    def test_logout_form_contains_csrf_token_and_uses_post(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("accounts:student_dashboard")
        )

        self.assertContains(
            response,
            f'action="{reverse("accounts:logout")}"',
        )
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')


class AccountIdentityLogoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = User.objects.create_user(
            username="identity_student",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

    def test_logout_succeeds_with_valid_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.student)

        page = client.get(reverse("accounts:student_dashboard"))
        self.assertEqual(page.status_code, 200)

        csrf_token = page.cookies["csrftoken"].value

        response = client.post(
            reverse("accounts:logout"),
            HTTP_X_CSRFTOKEN=csrf_token,
        )

        self.assertRedirects(
            response,
            reverse("accounts:login"),
            fetch_redirect_response=False,
        )

        self.assertNotIn("_auth_user_id", client.session)
