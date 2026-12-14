
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from modules.courses.models import Category, Course, CourseVersion, CourseTranslation

User = get_user_model()


class CourseTranslationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email="translation-owner@example.com",
            password="TestPassword123!",
        )

        cls.category = Category.objects.create()

        cls.course = Course.objects.create(
            owner=cls.user,
            category=cls.category,
            code="translation-test-course",
        )

        cls.version = CourseVersion.objects.create(
            course=cls.course,
            version_number=1,
            created_by=cls.user,
        )

    def create_translation(self, language="fa"):
        return CourseTranslation.objects.create(
            version=self.version,
            language=language,
            title=f"Course {language}",
            description="Course description",
        )

    def publish_version(self):
        self.version.status = CourseVersion.Status.IN_REVIEW
        self.version.save()

        self.version.status = CourseVersion.Status.APPROVED
        self.version.save()

        self.version.status = CourseVersion.Status.PUBLISHED
        from django.utils import timezone
        self.version.published_at = timezone.now()
        self.version.save()

    def test_translation_can_be_created_in_supported_languages(self):
        for language in ["fa", "ps", "en"]:
            translation = self.create_translation(language)
            self.assertEqual(translation.language, language)

    def test_duplicate_language_for_same_version_is_rejected(self):
        self.create_translation("fa")

        with self.assertRaises(ValidationError):
            self.create_translation("fa")

    def test_draft_translation_can_be_updated(self):
        translation = self.create_translation()
        translation.title = "Updated course title"
        translation.save()

        translation.refresh_from_db()
        self.assertEqual(translation.title, "Updated course title")

    def test_draft_translation_can_be_deleted(self):
        translation = self.create_translation()
        translation.delete()

        self.assertFalse(
            CourseTranslation.objects.filter(pk=translation.pk).exists()
        )

    def test_published_version_translation_cannot_be_created(self):
        self.publish_version()

        with self.assertRaises(ValidationError):
            self.create_translation("ps")

    def test_published_version_translation_cannot_be_updated(self):
        translation = self.create_translation()
        self.publish_version()

        translation.title = "Changed after publication"

        with self.assertRaises(ValidationError):
            translation.save()

    def test_published_version_translation_cannot_be_deleted(self):
        translation = self.create_translation()
        self.publish_version()

        with self.assertRaises(ValidationError):
            translation.delete()

    def test_rejected_version_translation_cannot_be_created(self):
        self.version.status = CourseVersion.Status.IN_REVIEW
        self.version.save()

        self.version.status = CourseVersion.Status.REJECTED
        self.version.save()

        with self.assertRaises(ValidationError):
            self.create_translation("en")
