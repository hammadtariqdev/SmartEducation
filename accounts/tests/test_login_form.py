
from django.test import TestCase

from accounts.forms import LoginForm


class LoginFormTests(TestCase):
    def test_form_contains_required_authentication_fields(self):
        form = LoginForm()

        self.assertIn("username", form.fields)
        self.assertIn("password", form.fields)
        self.assertIn("remember", form.fields)

    def test_username_is_required(self):
        form = LoginForm(
            data={
                "username": "",
                "password": "TestPassword123!",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)

    def test_password_is_required(self):
        form = LoginForm(
            data={
                "username": "teststudent",
                "password": "",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("password", form.errors)

    def test_remember_me_is_optional(self):
        form = LoginForm(
            data={
                "username": "teststudent",
                "password": "TestPassword123!",
            }
        )

        self.assertFalse(form.fields["remember"].required)

    def test_remember_me_defaults_to_false(self):
        form = LoginForm()

        self.assertFalse(form.fields["remember"].initial)

    def test_password_widget_does_not_display_password(self):
        form = LoginForm()

        self.assertEqual(
            form.fields["password"].widget.input_type,
            "password",
        )

    def test_username_has_autocomplete_attribute(self):
        form = LoginForm()

        self.assertEqual(
            form.fields["username"].widget.attrs["autocomplete"],
            "username",
        )

    def test_password_has_autocomplete_attribute(self):
        form = LoginForm()

        self.assertEqual(
            form.fields["password"].widget.attrs["autocomplete"],
            "current-password",
        )
