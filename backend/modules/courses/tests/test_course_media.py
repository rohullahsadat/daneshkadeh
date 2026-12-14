from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from core.storage.models import StorageProvider, StorageLocation, StoredFile
from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseMedia,
)
User = get_user_model()
class CourseMediaTests(TestCase):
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
        cls.provider = StorageProvider.objects.create(
            code="local",
            name="Local Storage",
            provider_type=StorageProvider.ProviderType.LOCAL,
        )
        cls.location = StorageLocation.objects.create(
            code="course-media",
            name="Course Media",
            purpose=StorageLocation.Purpose.COURSE_RESOURCE,
            provider=cls.provider,
        )
    def create_stored_file(self, name="image.jpg"):
        return StoredFile.objects.create(
            location=self.location,
            original_name=name,
            storage_key=f"courses/{name}",
            content_type="image/jpeg",
            file_size=1024,
            module="courses",
            resource_type="course_media",
        )
    def create_media(self, **kwargs):
        defaults = {
            "version": self.version,
            "stored_file": self.create_stored_file(),
            "media_type": CourseMedia.MediaType.THUMBNAIL,
        }
        defaults.update(kwargs)
        return CourseMedia.objects.create(**defaults)
    def publish_version(self):
        self.version.status = CourseVersion.Status.IN_REVIEW
        self.version.save()
        self.version.status = CourseVersion.Status.APPROVED
        self.version.save()
        from django.utils import timezone
        self.version.status = CourseVersion.Status.PUBLISHED
        self.version.published_at = timezone.now()
        self.version.save()
    def reject_version(self):
        self.version.status = CourseVersion.Status.IN_REVIEW
        self.version.save()
        self.version.status = CourseVersion.Status.REJECTED
        self.version.save()
    def test_media_can_be_created(self):
        media = self.create_media()
        self.assertEqual(media.version, self.version)
        self.assertEqual(media.media_type, CourseMedia.MediaType.THUMBNAIL)
    def test_all_media_types_are_supported(self):
        media_types = [
            CourseMedia.MediaType.THUMBNAIL,
            CourseMedia.MediaType.COVER,
            CourseMedia.MediaType.PROMO_VIDEO,
        ]
        for media_type in media_types:
            media = self.create_media(
                media_type=media_type,
            )
            self.assertEqual(media.media_type, media_type)
    def test_default_sort_order_is_zero(self):
        media = self.create_media()
        self.assertEqual(media.sort_order, 0)
    def test_sort_order_can_be_saved(self):
        media = self.create_media(sort_order=5)
        self.assertEqual(media.sort_order, 5)
    def test_media_can_be_updated_in_draft(self):
        media = self.create_media()
        new_file = self.create_stored_file("cover.jpg")
        media.stored_file = new_file
        media.media_type = CourseMedia.MediaType.COVER
        media.save()
        media.refresh_from_db()
        self.assertEqual(media.stored_file, new_file)
        self.assertEqual(media.media_type, CourseMedia.MediaType.COVER)
    def test_media_can_be_deleted_in_draft(self):
        media = self.create_media()
        media_id = media.id
        media.delete()
        self.assertFalse(
            CourseMedia.objects.filter(id=media_id).exists()
        )
    def test_multiple_media_can_exist_for_version(self):
        self.create_media(
            media_type=CourseMedia.MediaType.THUMBNAIL,
        )
        self.create_media(
            media_type=CourseMedia.MediaType.COVER,
        )
        self.assertEqual(
            CourseMedia.objects.filter(version=self.version).count(),
            2,
        )
    def test_media_ordering(self):
        second = self.create_media(
            sort_order=2,
            media_type=CourseMedia.MediaType.COVER,
        )
        first = self.create_media(
            sort_order=1,
            media_type=CourseMedia.MediaType.THUMBNAIL,
        )
        media = list(
            CourseMedia.objects.filter(version=self.version)
        )
        self.assertEqual(media[0], first)
        self.assertEqual(media[1], second)
    def test_media_cannot_be_created_for_published_version(self):
        self.publish_version()
        with self.assertRaises(ValidationError):
            self.create_media()
    def test_media_cannot_be_updated_after_publication(self):
        media = self.create_media()
        self.publish_version()
        media.sort_order = 10
        with self.assertRaises(ValidationError):
            media.save()
    def test_media_cannot_be_deleted_after_publication(self):
        media = self.create_media()
        self.publish_version()
        with self.assertRaises(ValidationError):
            media.delete()
    def test_media_cannot_be_created_for_rejected_version(self):
        self.reject_version()
        with self.assertRaises(ValidationError):
            self.create_media()
    def test_media_cannot_be_updated_after_rejection(self):
        media = self.create_media()
        self.reject_version()
        media.sort_order = 10
        with self.assertRaises(ValidationError):
            media.save()
    def test_media_cannot_be_deleted_after_rejection(self):
        media = self.create_media()
        self.reject_version()
        with self.assertRaises(ValidationError):
            media.delete()
    def test_string_representation(self):
        media = self.create_media()
        self.assertEqual(
            str(media),
            f"{self.version} - {media.media_type}",
        )
