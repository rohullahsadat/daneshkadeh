from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseSection,
    CourseLesson,
)
User = get_user_model()
class CourseLessonTests(TestCase):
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
        cls.section = CourseSection.objects.create(
            version=cls.version,
            title="Introduction",
        )
    def create_lesson(self, **kwargs):
        defaults = {
            "section": self.section,
            "title": "Test lesson",
        }
        defaults.update(kwargs)
        return CourseLesson.objects.create(**defaults)
    def publish_version(self, version):
        version.status = CourseVersion.Status.IN_REVIEW
        version.save()
        version.status = CourseVersion.Status.APPROVED
        version.save()
        version.status = CourseVersion.Status.PUBLISHED
        from django.utils import timezone
        version.published_at = timezone.now()
        version.save()
    def reject_version(self, version):
        version.status = CourseVersion.Status.IN_REVIEW
        version.save()
        version.status = CourseVersion.Status.REJECTED
        version.save()
    def test_default_values(self):
        lesson = self.create_lesson()
        self.assertEqual(lesson.lesson_type, CourseLesson.LessonType.VIDEO)
        self.assertEqual(lesson.sort_order, 0)
        self.assertEqual(lesson.duration_seconds, 0)
        self.assertFalse(lesson.is_preview)
        self.assertFalse(lesson.is_published)
    def test_lesson_can_be_created(self):
        lesson = self.create_lesson()
        self.assertEqual(lesson.title, "Test lesson")
        self.assertEqual(lesson.section, self.section)
    def test_all_lesson_types_are_supported(self):
        lesson_types = [
            CourseLesson.LessonType.VIDEO,
            CourseLesson.LessonType.AUDIO,
            CourseLesson.LessonType.ARTICLE,
            CourseLesson.LessonType.LIVE,
            CourseLesson.LessonType.DOWNLOAD,
        ]
        for index, lesson_type in enumerate(lesson_types):
            lesson = self.create_lesson(
                title=f"Lesson {index}",
                lesson_type=lesson_type,
            )
            self.assertEqual(lesson.lesson_type, lesson_type)
    def test_lesson_duration_can_be_saved(self):
        lesson = self.create_lesson(duration_seconds=600)
        self.assertEqual(lesson.duration_seconds, 600)
    def test_preview_lesson_can_be_created(self):
        lesson = self.create_lesson(is_preview=True)
        self.assertTrue(lesson.is_preview)
    def test_published_lesson_flag_can_be_set_in_draft(self):
        lesson = self.create_lesson(is_published=True)
        self.assertTrue(lesson.is_published)
    def test_lesson_can_be_updated_in_draft(self):
        lesson = self.create_lesson()
        lesson.title = "Updated lesson"
        lesson.save()
        lesson.refresh_from_db()
        self.assertEqual(lesson.title, "Updated lesson")
    def test_lesson_can_be_deleted_in_draft(self):
        lesson = self.create_lesson()
        lesson_id = lesson.id
        lesson.delete()
        self.assertFalse(
            CourseLesson.objects.filter(id=lesson_id).exists()
        )
    def test_multiple_lessons_can_exist_in_section(self):
        self.create_lesson(title="Lesson one", sort_order=1)
        self.create_lesson(title="Lesson two", sort_order=2)
        self.assertEqual(
            CourseLesson.objects.filter(section=self.section).count(),
            2,
        )
    def test_lesson_cannot_be_created_for_published_version(self):
        self.publish_version(self.version)
        with self.assertRaises(ValidationError):
            self.create_lesson(title="New lesson")
    def test_lesson_cannot_be_updated_after_publication(self):
        lesson = self.create_lesson()
        self.publish_version(self.version)
        lesson.title = "Changed lesson"
        with self.assertRaises(ValidationError):
            lesson.save()
    def test_lesson_cannot_be_deleted_after_publication(self):
        lesson = self.create_lesson()
        self.publish_version(self.version)
        with self.assertRaises(ValidationError):
            lesson.delete()
    def test_lesson_cannot_be_created_for_rejected_version(self):
        self.reject_version(self.version)
        with self.assertRaises(ValidationError):
            self.create_lesson(title="New lesson")
    def test_lesson_cannot_be_updated_after_rejection(self):
        lesson = self.create_lesson()
        self.reject_version(self.version)
        lesson.title = "Changed lesson"
        with self.assertRaises(ValidationError):
            lesson.save()
    def test_lesson_cannot_be_deleted_after_rejection(self):
        lesson = self.create_lesson()
        self.reject_version(self.version)
        with self.assertRaises(ValidationError):
            lesson.delete()
    def test_string_representation(self):
        lesson = self.create_lesson()
        self.assertEqual(str(lesson), "Test lesson")
