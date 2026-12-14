from django.contrib.auth import authenticate
from django.test import TestCase

from core.accounts.models import User


class EmailOrPhoneAuthenticationTests(TestCase):

    def setUp(self):
        self.password = "StrongPassword123!"

        self.user = User.objects.create_user(
            email="student@example.com",
            phone_number="+93701234567",
            password=self.password,
        )

    def test_login_with_email(self):
        user = authenticate(
            username="student@example.com",
            password=self.password,
        )

        self.assertEqual(user, self.user)

    def test_login_with_phone(self):
        user = authenticate(
            username="+93701234567",
            password=self.password,
        )

        self.assertEqual(user, self.user)

    def test_login_with_wrong_password(self):
        user = authenticate(
            username="student@example.com",
            password="WrongPassword123!",
        )

        self.assertIsNone(user)

    def test_login_with_unknown_email(self):
        user = authenticate(
            username="unknown@example.com",
            password=self.password,
        )

        self.assertIsNone(user)

    def test_inactive_user_cannot_login(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        user = authenticate(
            username="student@example.com",
            password=self.password,
        )

        self.assertIsNone(user)