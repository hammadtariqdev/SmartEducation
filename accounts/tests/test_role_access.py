from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class RoleAccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = User.objects.create_user(
            username="role_student",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        cls.teacher = User.objects.create_user(
            username="role_teacher",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )
        # Application administrator, not necessarily Django staff.
        cls.admin = User.objects.create_user(
            username="role_admin",
            password="TestPassword123!",
            role=User.Role.ADMIN,
        )

        cls.workspaces = {
            User.Role.STUDENT: reverse("accounts:student_dashboard"),
            User.Role.TEACHER: reverse("accounts:teacher_workspace"),
            User.Role.ADMIN: reverse("accounts:admin_workspace"),
        }

    def test_anonymous_users_cannot_access_protected_pages(self):
        protected_urls = [
            reverse("accounts:home"),
            *self.workspaces.values(),
        ]

        for url in protected_urls:
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith(reverse("accounts:login")))

    def test_each_role_can_access_its_own_workspace(self):
        users = {
            User.Role.STUDENT: self.student,
            User.Role.TEACHER: self.teacher,
            User.Role.ADMIN: self.admin,
        }

        for role, user in users.items():
            with self.subTest(role=role):
                self.client.force_login(user)

                response = self.client.get(self.workspaces[role])

                self.assertEqual(response.status_code, 200)

                self.client.logout()

    def test_users_cannot_access_another_roles_workspace(self):
        users = {
            User.Role.STUDENT: self.student,
            User.Role.TEACHER: self.teacher,
            User.Role.ADMIN: self.admin,
        }

        for current_role, user in users.items():
            self.client.force_login(user)

            for target_role, target_url in self.workspaces.items():
                if current_role == target_role:
                    continue

                with self.subTest(
                    current_role=current_role,
                    target_role=target_role,
                ):
                    response = self.client.get(target_url)

                    self.assertRedirects(
                        response,
                        reverse("accounts:home"),
                        fetch_redirect_response=False,
                    )

            self.client.logout()

    def test_role_home_redirects_to_correct_workspace(self):
        users = {
            User.Role.STUDENT: self.student,
            User.Role.TEACHER: self.teacher,
            User.Role.ADMIN: self.admin,
        }

        for role, user in users.items():
            self.client.force_login(user)

            response = self.client.get(reverse("accounts:home"))

            self.assertRedirects(
                response,
                self.workspaces[role],
                fetch_redirect_response=False,
            )

            self.client.logout()

    def test_application_admin_does_not_automatically_get_django_staff_access(self):
        self.assertEqual(self.admin.role, User.Role.ADMIN)
        self.assertFalse(self.admin.is_staff)
        self.assertFalse(self.admin.is_superuser)
