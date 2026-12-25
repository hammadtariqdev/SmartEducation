from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class RegistrationTests(TestCase):
    def test_student_registration(self):
        response = self.client.post(
            reverse("accounts:register_student"),
            {
                "first_name": "Ali",
                "last_name": "Khan",
                "email": "student@example.com",
                "password1": "StrongTestPassword123!",
                "password2": "StrongTestPassword123!",
            },
        )

        user = User.objects.get(email="student@example.com")

        self.assertRegex(user.username, r"^STD-[A-F0-9]{10}$")
        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertEqual(
            user.teacher_status,
            User.TeacherStatus.NOT_APPLICABLE,
        )
        self.assertTrue(user.check_password("StrongTestPassword123!"))
        self.assertEqual(
            self.client.session["_auth_user_id"],
            str(user.pk),
        )
        self.assertRedirects(
            response,
            reverse("accounts:student_dashboard"),
        )

    def test_teacher_registration(self):
        response = self.client.post(
            reverse("accounts:register_teacher"),
            {
                "first_name": "Sara",
                "last_name": "Ahmed",
                "email": "teacher@example.com",
                "password1": "StrongTestPassword123!",
                "password2": "StrongTestPassword123!",
            },
        )

        user = User.objects.get(email="teacher@example.com")

        self.assertRegex(user.username, r"^TCH-[A-F0-9]{10}$")
        self.assertEqual(user.role, User.Role.TEACHER)
        self.assertEqual(
            user.teacher_status,
            User.TeacherStatus.PENDING,
        )
        self.assertTrue(user.check_password("StrongTestPassword123!"))
        self.assertEqual(
            self.client.session["_auth_user_id"],
            str(user.pk),
        )
        self.assertRedirects(
            response,
            reverse("accounts:teacher_application_status"),
        )

    def test_submitted_role_cannot_escalate_privileges(self):
        self.client.post(
            reverse("accounts:register_student"),
            {
                "first_name": "Test",
                "last_name": "User",
                "email": "attack@example.com",
                "password1": "StrongTestPassword123!",
                "password2": "StrongTestPassword123!",
                "role": User.Role.ADMIN,
            },
        )

        user = User.objects.get(email="attack@example.com")

        self.assertRegex(user.username, r"^STD-[A-F0-9]{10}$")
        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertFalse(user.is_superuser)
        self.assertFalse(user.is_staff)

    def test_duplicate_email_is_rejected_case_insensitively(self):
        User.objects.create_user(
            username="existing",
            email="existing@example.com",
            password="StrongTestPassword123!",
        )

        response = self.client.post(
            reverse("accounts:register_student"),
            {
                "first_name": "Another",
                "last_name": "User",
                "email": "EXISTING@example.com",
                "password1": "StrongTestPassword123!",
                "password2": "StrongTestPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.count(), 1)

    def test_password_mismatch_is_rejected(self):
        response = self.client.post(
            reverse("accounts:register_student"),
            {
                "first_name": "Test",
                "last_name": "User",
                "email": "mismatch@example.com",
                "password1": "StrongTestPassword123!",
                "password2": "DifferentPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(email="mismatch@example.com").exists()
        )

    def test_authenticated_user_cannot_access_registration(self):
        existing_user = User.objects.create_user(
            username="alreadyregistered",
            password="StrongTestPassword123!",
            role=User.Role.STUDENT,
        )

        self.client.force_login(existing_user)

        response = self.client.get(
            reverse("accounts:register_teacher")
        )

        self.assertRedirects(
            response,
            reverse("accounts:home"),
            fetch_redirect_response=False,
        )
        self.assertEqual(User.objects.count(), 1)

    def test_registration_page_loads(self):
        response = self.client.get(
            reverse("accounts:register_student")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create your account")
        self.assertContains(response, "student")
        self.assertContains(response, "csrfmiddlewaretoken")