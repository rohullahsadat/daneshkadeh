from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseLanguage,
)
User = get_user_model()
class CourseLanguageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email="author@example.com",
            password="TestPassword123!",
        )
        cls.category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.user,
            category=cls.category,
            code="test-course",
        )
        cls.version = CourseVersion.objects.create(
            course=cls.course,
            version_number=1,
            created_by=cls.user,
        )
    def create_language(self, **kwargs):
        defaults = {
            "version": self.version,
            "language": CourseLanguage.Language.FARSI,
        }
        defaults.update(kwargs)
        return CourseLanguage.objects.create(**defaults)
    def test_default_media_features(self):
        language = self.create_language()
        self.assertFalse(language.has_audio)
        self.assertFalse(language.has_subtitles)
        self.assertFalse(language.has_transcript)
    def test_supported_languages(self):
        self.assertEqual(
            [choice[0] for choice in CourseLanguage.Language.choices],
            ["fa", "ps", "en"],
        )
    def test_language_can_be_created(self):
        language = self.create_language()
        self.assertEqual(language.version, self.version)
        self.assertEqual(language.language, "fa")
    def test_audio_subtitles_and_transcript_can_be_enabled(self):
        language = self.create_language(
            has_audio=True,
            has_subtitles=True,
            has_transcript=True,
        )
        self.assertTrue(language.has_audio)
        self.assertTrue(language.has_subtitles)
        self.assertTrue(language.has_transcript)
    def test_duplicate_language_for_version_is_rejected(self):
        self.create_language()
        with self.assertRaises(Exception):
            self.create_language()
    def test_different_languages_can_exist_for_same_version(self):
        self.create_language(language=CourseLanguage.Language.FARSI)
        self.create_language(language=CourseLanguage.Language.PASHTO)
        self.create_language(language=CourseLanguage.Language.ENGLISH)
        self.assertEqual(
            CourseLanguage.objects.filter(version=self.version).count(),
            3,
        )
    def test_same_language_can_exist_for_another_version(self):
        self.create_language()
        second_version = CourseVersion.objects.create(
            course=self.course,
            version_number=2,
            created_by=self.user,
        )
        language = CourseLanguage.objects.create(
            version=second_version,
            language=CourseLanguage.Language.FARSI,
        )
        self.assertEqual(language.version, second_version)
    def test_language_can_be_updated_in_draft(self):
        language = self.create_language()
        language.has_audio = True
        language.save()
        language.refresh_from_db()
        self.assertTrue(language.has_audio)
    def test_language_can_be_deleted_in_draft(self):
        language = self.create_language()
        language_id = language.id
        language.delete()
        self.assertFalse(
            CourseLanguage.objects.filter(id=language_id).exists()
        )
    def test_language_cannot_be_created_for_published_version(self):
        version = CourseVersion.objects.create(
            course=self.course,
            version_number=2,
            created_by=self.user,
        )
        version.status = CourseVersion.Status.IN_REVIEW
        version.save()
        version.status = CourseVersion.Status.APPROVED
        version.save()
        version.status = CourseVersion.Status.PUBLISHED
        version.published_at = __import__(
            "django.utils.timezone", fromlist=["now"]
        ).now()
        version.save()
        with self.assertRaises(ValidationError):
            CourseLanguage.objects.create(
                version=version,
                language=CourseLanguage.Language.FARSI,
            )
    def test_language_cannot_be_updated_after_publication(self):
        language = self.create_language()
        self.publish_version(self.version)
        language.has_audio = True
        with self.assertRaises(ValidationError):
            language.save()
    def test_language_cannot_be_deleted_after_publication(self):
        language = self.create_language()
        self.publish_version(self.version)
        with self.assertRaises(ValidationError):
            language.delete()
    def test_language_cannot_be_changed_for_rejected_version(self):
        language = self.create_language()
        self.version.status = CourseVersion.Status.IN_REVIEW
        self.version.save()
        self.version.status = CourseVersion.Status.REJECTED
        self.version.save()
        language.has_audio = True
        with self.assertRaises(ValidationError):
            language.save()
    def test_string_representation(self):
        language = self.create_language()
        self.assertEqual(
            str(language),
            f"{self.course.code} - v1 - fa",
        )
    def publish_version(self, version):
        version.status = CourseVersion.Status.IN_REVIEW
        version.save()
        version.status = CourseVersion.Status.APPROVED
        version.save()
        version.status = CourseVersion.Status.PUBLISHED
        from django.utils import timezone
        version.published_at = timezone.now()
        version.save()
