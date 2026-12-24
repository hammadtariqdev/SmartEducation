
from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class UserModelTests(TestCase):
    def test_default_role_is_student(self):
        user = User.objects.create_user(
            username="defaultstudent",
            password="TestPassword123!",
        )

        self.assertEqual(user.role, User.Role.STUDENT)

    def test_student_role_can_be_assigned(self):
        user = User.objects.create_user(
            username="student",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        self.assertEqual(user.role, User.Role.STUDENT)

    def test_teacher_role_can_be_assigned(self):
        user = User.objects.create_user(
            username="teacher",
            password="TestPassword123!",
            role=User.Role.TEACHER,
        )

        self.assertEqual(user.role, User.Role.TEACHER)

    def test_admin_role_can_be_assigned(self):
        user = User.objects.create_user(
            username="administrator",
            password="TestPassword123!",
            role=User.Role.ADMIN,
        )

        self.assertEqual(user.role, User.Role.ADMIN)

    def test_superuser_defaults_to_admin_role(self):
        user = User.objects.create_superuser(
            username="superadmin",
            email="admin@example.com",
            password="TestPassword123!",
        )

        self.assertEqual(user.role, User.Role.ADMIN)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_staff)

    def test_password_is_hashed(self):
        password = "TestPassword123!"

        user = User.objects.create_user(
            username="hasheduser",
            password=password,
        )

        self.assertNotEqual(user.password, password)
        self.assertTrue(user.check_password(password))

    def test_string_representation_contains_username(self):
        user = User.objects.create_user(
            username="displayuser",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        self.assertIn("displayuser", str(user))
        self.assertIn("Student", str(user))
