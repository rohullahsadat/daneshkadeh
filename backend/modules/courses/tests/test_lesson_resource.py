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
    LessonResource,
)
class LessonResourceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        cls.user = User.objects.create_user(
            email="lesson-resource-owner@example.com",
            password="TestPassword123!",
        )
        category = Category.objects.create()
        course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="lesson-resource-course",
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
            code="resource_local",
            name="Resource Local Storage",
            provider_type=StorageProvider.ProviderType.LOCAL,
        )
        location = StorageLocation.objects.create(
            code="resource_storage",
            name="Resource Storage",
            purpose=StorageLocation.Purpose.COURSE_RESOURCE,
            provider=provider,
        )
        cls.stored_file = StoredFile.objects.create(
            location=location,
            original_name="lesson-resource.pdf",
            storage_key="courses/test/lesson-resource.pdf",
            content_type="application/pdf",
            file_size=2048,
            status=StoredFile.Status.ACTIVE,
            visibility=StoredFile.Visibility.PRIVATE,
            owner=cls.user,
            module="courses",
            resource_type="lesson_resource",
        )
    def create_resource(self, **kwargs):
        defaults = {
            "lesson": self.lesson,
            "stored_file": self.stored_file,
            "title": "Course PDF",
            "resource_type": LessonResource.ResourceType.PDF,
            "sort_order": 0,
            "is_downloadable": True,
        }
        defaults.update(kwargs)
        return LessonResource.objects.create(**defaults)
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
    def test_resource_can_be_created(self):
        resource = self.create_resource()
        self.assertEqual(resource.lesson, self.lesson)
        self.assertEqual(resource.stored_file, self.stored_file)
        self.assertEqual(resource.title, "Course PDF")
        self.assertTrue(resource.is_downloadable)
    def test_all_resource_types_can_be_used(self):
        for index, resource_type in enumerate(
            LessonResource.ResourceType.values
        ):
            stored_file = StoredFile.objects.create(
                location=self.stored_file.location,
                original_name=f"resource-{index}.bin",
                storage_key=f"courses/test/resource-{index}.bin",
                content_type="application/octet-stream",
                file_size=100,
                status=StoredFile.Status.ACTIVE,
                owner=self.user,
                module="courses",
                resource_type="lesson_resource",
            )
            resource = self.create_resource(
                stored_file=stored_file,
                resource_type=resource_type,
                sort_order=index,
            )
            self.assertEqual(resource.resource_type, resource_type)
    def test_same_file_cannot_be_added_twice_to_one_lesson(self):
        self.create_resource()
        with self.assertRaises(ValidationError):
            self.create_resource()
    def test_same_file_can_be_added_to_another_lesson(self):
        other_section = CourseSection.objects.create(
            version=self.version,
            title="Second section",
        )
        other_lesson = CourseLesson.objects.create(
            section=other_section,
            title="Second lesson",
        )
        resource = self.create_resource(lesson=other_lesson)
        self.assertEqual(resource.lesson, other_lesson)
    def test_multiple_resources_can_be_added_to_a_lesson(self):
        second_file = StoredFile.objects.create(
            location=self.stored_file.location,
            original_name="second.pdf",
            storage_key="courses/test/second.pdf",
            content_type="application/pdf",
            file_size=500,
            status=StoredFile.Status.ACTIVE,
            owner=self.user,
            module="courses",
            resource_type="lesson_resource",
        )
        self.create_resource()
        self.create_resource(
            stored_file=second_file,
            title="Second PDF",
        )
        self.assertEqual(
            LessonResource.objects.filter(lesson=self.lesson).count(),
            2,
        )
    def test_resource_can_be_non_downloadable(self):
        resource = self.create_resource(is_downloadable=False)
        self.assertFalse(resource.is_downloadable)
    def test_resource_can_be_updated_in_draft_version(self):
        resource = self.create_resource()
        resource.title = "Updated resource"
        resource.save()
        resource.refresh_from_db()
        self.assertEqual(resource.title, "Updated resource")
    def test_resource_can_be_deleted_in_draft_version(self):
        resource = self.create_resource()
        resource.delete()
        self.assertFalse(
            LessonResource.objects.filter(pk=resource.pk).exists()
        )
    def test_published_version_resource_cannot_be_created(self):
        self.publish_version()
        with self.assertRaises(ValidationError):
            self.create_resource()
    def test_published_version_resource_cannot_be_updated(self):
        resource = self.create_resource()
        self.publish_version()
        resource.title = "Changed after publication"
        with self.assertRaises(ValidationError):
            resource.save()
    def test_published_version_resource_cannot_be_deleted(self):
        resource = self.create_resource()
        self.publish_version()
        with self.assertRaises(ValidationError):
            resource.delete()
    def test_rejected_version_resource_cannot_be_created(self):
        self.reject_version()
        with self.assertRaises(ValidationError):
            self.create_resource()
    def test_rejected_version_resource_cannot_be_updated(self):
        resource = self.create_resource()
        self.reject_version()
        resource.title = "Changed after rejection"
        with self.assertRaises(ValidationError):
            resource.save()
    def test_rejected_version_resource_cannot_be_deleted(self):
        resource = self.create_resource()
        self.reject_version()
        with self.assertRaises(ValidationError):
            resource.delete()
