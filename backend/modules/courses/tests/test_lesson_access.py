from datetime import timedelta
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseSection,
    CourseLesson,
    LessonAccess,
)
class LessonAccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        cls.user = User.objects.create_user(
            email="lesson-access-owner@example.com",
            password="TestPassword123!",
        )
        category = Category.objects.create()
        course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="lesson-access-course",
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
    def create_access(self, **kwargs):
        defaults = {
            "lesson": self.lesson,
            "access_type": LessonAccess.AccessType.ENROLLED,
        }
        defaults.update(kwargs)
        return LessonAccess.objects.create(**defaults)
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
    def test_access_can_be_created(self):
        access = self.create_access()
        self.assertEqual(access.lesson, self.lesson)
        self.assertEqual(
            access.access_type,
            LessonAccess.AccessType.ENROLLED,
        )
    def test_all_access_types_can_be_used(self):
        for access_type in LessonAccess.AccessType.values:
            lesson = CourseLesson.objects.create(
                section=self.lesson.section,
                title=f"Lesson {access_type}",
            )
            access = self.create_access(
                lesson=lesson,
                access_type=access_type,
            )
            self.assertEqual(access.access_type, access_type)
    def test_default_access_type_is_enrolled(self):
        access = self.create_access()
        self.assertEqual(
            access.access_type,
            LessonAccess.AccessType.ENROLLED,
        )
    def test_each_lesson_can_have_only_one_access_record(self):
        self.create_access()
        with self.assertRaises(ValidationError):
            self.create_access()
    def test_access_can_have_available_from_date(self):
        start = timezone.now()
        access = self.create_access(available_from=start)
        self.assertEqual(access.available_from, start)
    def test_access_can_have_available_until_date(self):
        end = timezone.now() + timedelta(days=7)
        access = self.create_access(available_until=end)
        self.assertEqual(access.available_until, end)
    def test_access_can_have_valid_date_range(self):
        start = timezone.now()
        end = start + timedelta(days=7)
        access = self.create_access(
            available_from=start,
            available_until=end,
        )
        self.assertEqual(access.available_from, start)
        self.assertEqual(access.available_until, end)
    def test_access_rejects_invalid_date_range(self):
        start = timezone.now()
        end = start - timedelta(days=1)
        with self.assertRaises(ValidationError):
            self.create_access(
                available_from=start,
                available_until=end,
            )
    def test_access_can_be_updated_in_draft_version(self):
        access = self.create_access()
        access.access_type = LessonAccess.AccessType.FREE
        access.save()
        access.refresh_from_db()
        self.assertEqual(
            access.access_type,
            LessonAccess.AccessType.FREE,
        )
    def test_access_can_be_deleted_in_draft_version(self):
        access = self.create_access()
        access.delete()
        self.assertFalse(
            LessonAccess.objects.filter(pk=access.pk).exists()
        )
    def test_published_version_access_cannot_be_created(self):
        self.publish_version()
        with self.assertRaises(ValidationError):
            self.create_access()
    def test_published_version_access_cannot_be_updated(self):
        access = self.create_access()
        self.publish_version()
        access.access_type = LessonAccess.AccessType.FREE
        with self.assertRaises(ValidationError):
            access.save()
    def test_published_version_access_cannot_be_deleted(self):
        access = self.create_access()
        self.publish_version()
        with self.assertRaises(ValidationError):
            access.delete()
    def test_rejected_version_access_cannot_be_created(self):
        self.reject_version()
        with self.assertRaises(ValidationError):
            self.create_access()
    def test_rejected_version_access_cannot_be_updated(self):
        access = self.create_access()
        self.reject_version()
        access.access_type = LessonAccess.AccessType.FREE
        with self.assertRaises(ValidationError):
            access.save()
    def test_rejected_version_access_cannot_be_deleted(self):
        access = self.create_access()
        self.reject_version()
        with self.assertRaises(ValidationError):
            access.delete()
