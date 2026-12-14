
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseSettings,
)


User = get_user_model()


class CourseSettingsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email="settings-owner@example.com",
            password="TestPassword123!",
        )

        cls.category = Category.objects.create()

        cls.course = Course.objects.create(
            owner=cls.user,
            category=cls.category,
            code="settings-test-course",
        )

    def create_version(self, version_number=1):
        return CourseVersion.objects.create(
            course=self.course,
            version_number=version_number,
            created_by=self.user,
        )

    def test_create_settings_with_defaults(self):
        version = self.create_version()
        settings = CourseSettings.objects.create(version=version)

        self.assertEqual(
            settings.access_type,
            CourseSettings.AccessType.LIFETIME,
        )
        self.assertIsNone(settings.access_duration_days)
        self.assertTrue(settings.allow_self_paced)
        self.assertFalse(settings.allow_downloads)
        self.assertTrue(settings.allow_mobile_access)
        self.assertTrue(settings.allow_certificate)

    def test_one_settings_per_version(self):
        version = self.create_version()

        CourseSettings.objects.create(version=version)

        with self.assertRaises(Exception):
            CourseSettings.objects.create(version=version)

    def test_lifetime_access_without_duration(self):
        version = self.create_version()

        settings = CourseSettings(
            version=version,
            access_type=CourseSettings.AccessType.LIFETIME,
        )

        settings.full_clean()

    def test_limited_access_with_valid_duration(self):
        version = self.create_version()

        settings = CourseSettings(
            version=version,
            access_type=CourseSettings.AccessType.LIMITED,
            access_duration_days=30,
        )

        settings.full_clean()

    def test_limited_access_without_duration_is_invalid(self):
        version = self.create_version()

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                CourseSettings.objects.create(
                    version=version,
                    access_type=CourseSettings.AccessType.LIMITED,
                    access_duration_days=None,
                )

    def test_limited_access_with_zero_duration_is_invalid(self):
        version = self.create_version()

        settings = CourseSettings(
            version=version,
            access_type=CourseSettings.AccessType.LIMITED,
            access_duration_days=0,
        )

        with self.assertRaises(ValidationError):
            settings.full_clean()

    def test_non_limited_access_cannot_have_duration(self):
        version = self.create_version()

        settings = CourseSettings(
            version=version,
            access_type=CourseSettings.AccessType.LIFETIME,
            access_duration_days=30,
        )

        with self.assertRaises(ValidationError):
            settings.full_clean()

    def test_scheduled_access_without_duration(self):
        version = self.create_version()

        settings = CourseSettings(
            version=version,
            access_type=CourseSettings.AccessType.SCHEDULED,
        )

        settings.full_clean()

    def test_custom_permissions_can_be_set(self):
        version = self.create_version()

        settings = CourseSettings.objects.create(
            version=version,
            allow_self_paced=False,
            allow_downloads=True,
            allow_mobile_access=False,
            allow_certificate=False,
        )

        self.assertFalse(settings.allow_self_paced)
        self.assertTrue(settings.allow_downloads)
        self.assertFalse(settings.allow_mobile_access)
        self.assertFalse(settings.allow_certificate)
