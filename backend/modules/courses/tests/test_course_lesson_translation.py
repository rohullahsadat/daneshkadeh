from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from modules.courses.models import (
    CourseVersion,
    CourseLessonTranslation,
)


class CourseLessonTranslationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model
        from modules.courses.models import (
            Category,
            Course,
            CourseSection,
            CourseLesson,
        )

        User = get_user_model()

        cls.user = User.objects.create_user(
            email="lesson-translation-owner@example.com",
            password="TestPassword123!",
        )

        category = Category.objects.create()

        course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="lesson-translation-course",
        )

        cls.version = CourseVersion.objects.create(
            course=course,
            version_number=1,
            created_by=cls.user,
        )

        section = CourseSection.objects.create(
            version=cls.version,
            title="Introduction",
        )

        cls.lesson = CourseLesson.objects.create(
            section=section,
            title="Introduction lesson",
        )

    def create_translation(self, **kwargs):
        defaults = {
            "lesson": self.lesson,
            "language": "fa",
            "title": "عنوان درس",
            "description": "توضیحات درس",
        }
        defaults.update(kwargs)

        return CourseLessonTranslation.objects.create(**defaults)

    def publish_version(self):
        self.version.status = CourseVersion.Status.IN_REVIEW
        self.version.save()

        self.version.status = CourseVersion.Status.APPROVED
        self.version.save()

        self.version.status = CourseVersion.Status.PUBLISHED
        self.version.published_at = timezone.now()
        self.version.save()

    def reject_version(self):
        self.version.status = CourseVersion.Status.IN_REVIEW
        self.version.save()

        self.version.status = CourseVersion.Status.REJECTED
        self.version.save()

    def test_translation_can_be_created_in_all_languages(self):
        for language in ["fa", "ps", "en"]:
            translation = self.create_translation(
                language=language,
                title=f"Lesson {language}",
            )

            self.assertEqual(translation.language, language)

    def test_duplicate_language_for_same_lesson_is_rejected(self):
        self.create_translation()

        with self.assertRaises(ValidationError):
            self.create_translation()

    def test_same_language_can_be_used_for_different_lessons(self):
        from modules.courses.models import CourseLesson

        another_lesson = CourseLesson.objects.create(
            section=self.lesson.section,
            title="Another lesson",
        )

        first = self.create_translation(language="fa")

        second = self.create_translation(
            lesson=another_lesson,
            language="fa",
            title="عنوان درس دیگر",
        )

        self.assertEqual(first.language, second.language)

    def test_translation_can_be_updated_in_draft_version(self):
        translation = self.create_translation()
        translation.title = "عنوان ویرایش‌شده"
        translation.save()

        translation.refresh_from_db()

        self.assertEqual(translation.title, "عنوان ویرایش‌شده")

    def test_translation_can_be_deleted_in_draft_version(self):
        translation = self.create_translation()
        translation.delete()

        self.assertFalse(
            CourseLessonTranslation.objects.filter(
                pk=translation.pk
            ).exists()
        )

    def test_published_version_translation_cannot_be_created(self):
        self.publish_version()

        with self.assertRaises(ValidationError):
            self.create_translation()

    def test_published_version_translation_cannot_be_updated(self):
        translation = self.create_translation()
        self.publish_version()

        translation.title = "تغییر پس از انتشار"

        with self.assertRaises(ValidationError):
            translation.save()

    def test_published_version_translation_cannot_be_deleted(self):
        translation = self.create_translation()
        self.publish_version()

        with self.assertRaises(ValidationError):
            translation.delete()

    def test_rejected_version_translation_cannot_be_created(self):
        self.reject_version()

        with self.assertRaises(ValidationError):
            self.create_translation()

    def test_rejected_version_translation_cannot_be_updated(self):
        translation = self.create_translation()
        self.reject_version()

        translation.title = "تغییر پس از رد شدن"

        with self.assertRaises(ValidationError):
            translation.save()

    def test_rejected_version_translation_cannot_be_deleted(self):
        translation = self.create_translation()
        self.reject_version()

        with self.assertRaises(ValidationError):
            translation.delete()