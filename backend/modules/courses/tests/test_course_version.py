
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from modules.courses.models import Category, Course, CourseVersion


User = get_user_model()


class CourseVersionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email="version-owner@example.com",
            password="TestPassword123!",
        )

        cls.category = Category.objects.create()

        cls.course = Course.objects.create(
            owner=cls.user,
            category=cls.category,
            code="version-test-course",
        )

    def create_version(self, version_number=1):
        return CourseVersion.objects.create(
            course=self.course,
            version_number=version_number,
            created_by=self.user,
        )

    def test_new_version_starts_as_draft(self):
        version = self.create_version()

        self.assertEqual(
            version.status,
            CourseVersion.Status.DRAFT,
        )

    def test_new_version_cannot_start_as_published(self):
        with self.assertRaises(ValidationError):
            CourseVersion.objects.create(
                course=self.course,
                version_number=1,
                created_by=self.user,
                status=CourseVersion.Status.PUBLISHED,
                published_at=timezone.now(),
            )

    def test_version_number_must_be_unique_per_course(self):
        self.create_version(version_number=1)

        with self.assertRaises(ValidationError):
            self.create_version(version_number=1)

    def test_draft_can_be_submitted_for_review(self):
        version = self.create_version()

        version.status = CourseVersion.Status.IN_REVIEW
        version.save()

        version.refresh_from_db()

        self.assertEqual(
            version.status,
            CourseVersion.Status.IN_REVIEW,
        )

    def test_invalid_status_transition_is_rejected(self):
        version = self.create_version()

        version.status = CourseVersion.Status.PUBLISHED
        version.published_at = timezone.now()

        with self.assertRaises(ValidationError):
            version.save()

    def test_published_version_cannot_be_modified(self):
        version = self.create_version()

        version.status = CourseVersion.Status.IN_REVIEW
        version.save()

        version.status = CourseVersion.Status.APPROVED
        version.save()

        version.status = CourseVersion.Status.PUBLISHED
        version.published_at = timezone.now()
        version.save()

        version.change_summary = "Modified after publication"

        with self.assertRaises(ValidationError):
            version.save()

    def test_non_draft_version_cannot_be_deleted(self):
        version = self.create_version()

        version.status = CourseVersion.Status.IN_REVIEW
        version.save()

        with self.assertRaises(ValidationError):
            version.delete()

    def test_draft_version_can_be_deleted(self):
        version = self.create_version()

        version.delete()

        self.assertFalse(
            CourseVersion.objects.filter(pk=version.pk).exists()
        )
