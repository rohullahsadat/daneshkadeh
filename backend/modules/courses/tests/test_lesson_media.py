from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from core.storage.models import (
    StorageProvider,
    StorageLocation,
    StoredFile,
)
from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseSection,
    CourseLesson,
    LessonMedia,
)
class LessonMediaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        cls.user = User.objects.create_user(
            email="lesson-media-owner@example.com",
            password="TestPassword123!",
        )
        category = Category.objects.create()
        course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="lesson-media-course",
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
        provider = StorageProvider.objects.create(
            code="test_local",
            name="Test Local Storage",
            provider_type=StorageProvider.ProviderType.LOCAL,
        )
        location = StorageLocation.objects.create(
            code="test_course_video",
            name="Test Course Video Storage",
            purpose=StorageLocation.Purpose.COURSE_VIDEO,
            provider=provider,
        )
        cls.stored_file = StoredFile.objects.create(
            location=location,
            original_name="lesson-video.mp4",
            storage_key="courses/test/lesson-video.mp4",
            content_type="video/mp4",
            file_size=1024,
            status=StoredFile.Status.ACTIVE,
            visibility=StoredFile.Visibility.PRIVATE,
            owner=cls.user,
            module="courses",
            resource_type="lesson_media",
        )
    def create_media(self, **kwargs):
        defaults = {
            "lesson": self.lesson,
            "stored_file": self.stored_file,
            "media_type": LessonMedia.MediaType.VIDEO,
            "language": "",
            "sort_order": 0,
            "is_primary": False,
        }
        defaults.update(kwargs)
        return LessonMedia.objects.create(**defaults)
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
    def test_media_can_be_created(self):
        media = self.create_media(is_primary=True)
        self.assertEqual(media.lesson, self.lesson)
        self.assertEqual(media.stored_file, self.stored_file)
        self.assertEqual(media.media_type, LessonMedia.MediaType.VIDEO)
        self.assertTrue(media.is_primary)
    def test_all_media_types_can_be_used(self):
        for index, media_type in enumerate(LessonMedia.MediaType.values):
            media = self.create_media(
                media_type=media_type,
                sort_order=index,
            )
            self.assertEqual(media.media_type, media_type)
    def test_multiple_media_can_be_added_to_a_lesson(self):
        first = self.create_media()
        second = self.create_media(
            media_type=LessonMedia.MediaType.AUDIO,
        )
        self.assertEqual(
            LessonMedia.objects.filter(lesson=self.lesson).count(),
            2,
        )
        self.assertNotEqual(first.pk, second.pk)
    def test_only_one_primary_media_per_type_is_allowed(self):
        self.create_media(is_primary=True)
        with self.assertRaises(ValidationError):
            self.create_media(is_primary=True)
    def test_multiple_non_primary_media_of_same_type_are_allowed(self):
        self.create_media()
        second = self.create_media(sort_order=1)
        self.assertFalse(second.is_primary)
        self.assertEqual(
            LessonMedia.objects.filter(
                lesson=self.lesson,
                media_type=LessonMedia.MediaType.VIDEO,
                is_primary=False,
            ).count(),
            2,
        )
    def test_media_can_be_updated_in_draft_version(self):
        media = self.create_media()
        media.sort_order = 5
        media.save()
        media.refresh_from_db()
        self.assertEqual(media.sort_order, 5)
    def test_media_can_be_deleted_in_draft_version(self):
        media = self.create_media()
        media.delete()
        self.assertFalse(
            LessonMedia.objects.filter(pk=media.pk).exists()
        )
    def test_published_version_media_cannot_be_created(self):
        self.publish_version()
        with self.assertRaises(ValidationError):
            self.create_media()
    def test_published_version_media_cannot_be_updated(self):
        media = self.create_media()
        self.publish_version()
        media.sort_order = 10
        with self.assertRaises(ValidationError):
            media.save()
    def test_published_version_media_cannot_be_deleted(self):
        media = self.create_media()
        self.publish_version()
        with self.assertRaises(ValidationError):
            media.delete()
    def test_rejected_version_media_cannot_be_created(self):
        self.reject_version()
        with self.assertRaises(ValidationError):
            self.create_media()
    def test_rejected_version_media_cannot_be_updated(self):
        media = self.create_media()
        self.reject_version()
        media.sort_order = 10
        with self.assertRaises(ValidationError):
            media.save()
    def test_rejected_version_media_cannot_be_deleted(self):
        media = self.create_media()
        self.reject_version()
        with self.assertRaises(ValidationError):
            media.delete()
