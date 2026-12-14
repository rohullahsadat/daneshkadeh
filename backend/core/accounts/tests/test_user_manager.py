from django.test import TestCase

from core.accounts.models import User


class UserManagerTests(TestCase):

    def test_create_user_with_email(self):
        user = User.objects.create_user(
            email="student@example.com",
            password="StrongPassword123!",
        )

        self.assertEqual(user.email, "student@example.com")
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_user_with_phone(self):
        user = User.objects.create_user(
            phone_number="+93701234567",
            password="StrongPassword123!",
        )

        self.assertEqual(user.phone_number, "+93701234567")

    def test_create_user_requires_password(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(
                email="student@example.com",
            )

    def test_create_user_requires_contact(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(
                password="StrongPassword123!",
            )

    def test_regular_user_cannot_be_staff(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(
                email="student@example.com",
                password="StrongPassword123!",
                is_staff=True,
            )

    def test_regular_user_cannot_be_superuser(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(
                email="student@example.com",
                password="StrongPassword123!",
                is_superuser=True,
            )

    def test_create_superuser(self):
        user = User.objects.create_superuser(
            email="admin@example.com",
            password="StrongPassword123!",
        )

        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_active)

    def test_superuser_requires_email(self):
        with self.assertRaises(ValueError):
            User.objects.create_superuser(
                phone_number="+93701234567",
                password="StrongPassword123!",
            )