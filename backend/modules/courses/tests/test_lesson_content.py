from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseSection,
    CourseLesson,
    LessonContent,
)


class LessonContentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model

        User = get_user_model()

        cls.user = User.objects.create_user(
            email="lesson-content-owner@example.com",
            password="TestPassword123!",
        )

        category = Category.objects.create()

        course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="lesson-content-course",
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

    def create_content(self, **kwargs):
        defaults = {
            "lesson": self.lesson,
            "body": "Lesson body",
            "transcript": "Lesson transcript",
            "additional_notes": "Additional notes",
        }
        defaults.update(kwargs)

        return LessonContent.objects.create(**defaults)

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

    def test_content_can_be_created(self):
        content = self.create_content()

        self.assertEqual(content.lesson, self.lesson)
        self.assertEqual(content.body, "Lesson body")
        self.assertEqual(content.transcript, "Lesson transcript")
        self.assertEqual(content.additional_notes, "Additional notes")

    def test_content_fields_can_be_empty(self):
        content = self.create_content(
            body="",
            transcript="",
            additional_notes="",
        )

        self.assertEqual(content.body, "")
        self.assertEqual(content.transcript, "")
        self.assertEqual(content.additional_notes, "")

    def test_each_lesson_can_have_only_one_content_record(self):
        self.create_content()

        with self.assertRaises(ValidationError):
            self.create_content()

    def test_content_can_be_updated_in_draft_version(self):
        content = self.create_content()
        content.body = "Updated body"
        content.save()

        content.refresh_from_db()

        self.assertEqual(content.body, "Updated body")

    def test_content_can_be_deleted_in_draft_version(self):
        content = self.create_content()
        content.delete()

        self.assertFalse(
            LessonContent.objects.filter(pk=content.pk).exists()
        )

    def test_published_version_content_cannot_be_created(self):
        self.publish_version()

        with self.assertRaises(ValidationError):
            self.create_content()

    def test_published_version_content_cannot_be_updated(self):
        content = self.create_content()
        self.publish_version()

        content.body = "Changed after publication"

        with self.assertRaises(ValidationError):
            content.save()

    def test_published_version_content_cannot_be_deleted(self):
        content = self.create_content()
        self.publish_version()

        with self.assertRaises(ValidationError):
            content.delete()

    def test_rejected_version_content_cannot_be_created(self):
        self.reject_version()

        with self.assertRaises(ValidationError):
            self.create_content()

    def test_rejected_version_content_cannot_be_updated(self):
        content = self.create_content()
        self.reject_version()

        content.body = "Changed after rejection"

        with self.assertRaises(ValidationError):
            content.save()

    def test_rejected_version_content_cannot_be_deleted(self):
        content = self.create_content()
        self.reject_version()

        with self.assertRaises(ValidationError):
            content.delete()