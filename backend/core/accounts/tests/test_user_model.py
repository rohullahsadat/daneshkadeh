import uuid

from django.core.exceptions import ValidationError
from django.test import TestCase

from core.accounts.models import User


class UserModelTests(TestCase):

    def test_user_has_uuid_primary_key(self):
        user = User.objects.create_user(
            email="student@example.com",
            password="StrongPassword123!",
        )

        self.assertIsInstance(user.id, uuid.UUID)

    def test_email_is_normalized(self):
        user = User.objects.create_user(
            email="  STUDENT@EXAMPLE.COM  ",
            password="StrongPassword123!",
        )

        self.assertEqual(user.email, "student@example.com")

    def test_phone_number_is_normalized(self):
        user = User.objects.create_user(
            phone_number="+93701234567",
            password="StrongPassword123!",
        )

        self.assertEqual(user.phone_number, "+93701234567")

    def test_user_can_register_with_email_only(self):
        user = User.objects.create_user(
            email="email@example.com",
            password="StrongPassword123!",
        )

        self.assertIsNotNone(user.pk)
        self.assertIsNone(user.phone_number)

    def test_user_can_register_with_phone_only(self):
        user = User.objects.create_user(
            phone_number="+93701234567",
            password="StrongPassword123!",
        )

        self.assertIsNotNone(user.pk)
        self.assertIsNone(user.email)

    def test_user_requires_email_or_phone(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(
                password="StrongPassword123!",
            )

    def test_user_password_is_hashed(self):
        user = User.objects.create_user(
            email="secure@example.com",
            password="StrongPassword123!",
        )

        self.assertNotEqual(
            user.password,
            "StrongPassword123!",
        )

        self.assertTrue(
            user.check_password("StrongPassword123!")
        )

    def test_invalid_phone_number_is_rejected(self):
        with self.assertRaises(ValidationError):
            User.objects.create_user(
                phone_number="12345",
                password="StrongPassword123!",
            )

    def test_verified_email_requires_email_address(self):
        user = User(
            phone_number="+93701234567",
            email_verified=True,
        )

        with self.assertRaises(ValidationError):
            user.full_clean()