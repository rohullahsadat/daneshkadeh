from django.core.exceptions import ValidationError
from django.test import TestCase
from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseDuration,
)
class CourseDurationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        cls.user = User.objects.create_user(
            email="duration-owner@example.com",
            password="TestPassword123!",
        )
        category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="duration-course",
        )
        cls.draft_version = CourseVersion.objects.create(
            course=cls.course,
            version_number=1,
            created_by=cls.user,
        )
    def create_duration(self, **kwargs):
        defaults = {"version": self.draft_version}
        defaults.update(kwargs)
        return CourseDuration.objects.create(**defaults)
    def test_default_duration_values(self):
        duration = self.create_duration()
        self.assertEqual(duration.estimated_duration_minutes, 0)
        self.assertEqual(duration.total_video_minutes, 0)
        self.assertEqual(duration.total_lecture_count, 0)
        self.assertEqual(duration.total_section_count, 0)
    def test_duration_values_can_be_saved(self):
        duration = self.create_duration(
            estimated_duration_minutes=300,
            total_video_minutes=240,
            total_lecture_count=20,
            total_section_count=5,
        )
        self.assertEqual(duration.estimated_duration_minutes, 300)
        self.assertEqual(duration.total_video_minutes, 240)
        self.assertEqual(duration.total_lecture_count, 20)
        self.assertEqual(duration.total_section_count, 5)
    def test_duration_is_one_to_one_with_version(self):
        self.create_duration()
        with self.assertRaises(ValidationError):
            self.create_duration()
    def test_duration_can_be_updated_in_draft(self):
        duration = self.create_duration()
        duration.estimated_duration_minutes = 120
        duration.save()
        duration.refresh_from_db()
        self.assertEqual(duration.estimated_duration_minutes, 120)
    def test_duration_can_be_deleted_in_draft(self):
        duration = self.create_duration()
        duration_id = duration.pk
        duration.delete()
        self.assertFalse(
            CourseDuration.objects.filter(pk=duration_id).exists()
        )
    def test_duration_cannot_be_created_for_published_version(self):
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
        from django.utils import timezone
        version.published_at = timezone.now()
        version.save()
        with self.assertRaises(ValidationError):
            CourseDuration.objects.create(version=version)
    def test_duration_cannot_be_updated_after_publication(self):
        duration = self.create_duration()
        version = self.draft_version
        version.status = CourseVersion.Status.IN_REVIEW
        version.save()
        version.status = CourseVersion.Status.APPROVED
        version.save()
        version.status = CourseVersion.Status.PUBLISHED
        from django.utils import timezone
        version.published_at = timezone.now()
        version.save()
        duration.estimated_duration_minutes = 100
        with self.assertRaises(ValidationError):
            duration.save()
    def test_duration_cannot_be_deleted_after_publication(self):
        duration = self.create_duration()
        version = self.draft_version
        version.status = CourseVersion.Status.IN_REVIEW
        version.save()
        version.status = CourseVersion.Status.APPROVED
        version.save()
        version.status = CourseVersion.Status.PUBLISHED
        from django.utils import timezone
        version.published_at = timezone.now()
        version.save()
        with self.assertRaises(ValidationError):
            duration.delete()
    def test_duration_cannot_be_updated_after_rejection(self):
        duration = self.create_duration()
        version = self.draft_version
        version.status = CourseVersion.Status.IN_REVIEW
        version.save()
        version.status = CourseVersion.Status.REJECTED
        version.save()
        duration.total_video_minutes = 60
        with self.assertRaises(ValidationError):
            duration.save()
    def test_duration_cannot_be_deleted_after_rejection(self):
        duration = self.create_duration()
        version = self.draft_version
        version.status = CourseVersion.Status.IN_REVIEW
        version.save()
        version.status = CourseVersion.Status.REJECTED
        version.save()
        with self.assertRaises(ValidationError):
            duration.delete()
    def test_string_representation(self):
        duration = self.create_duration()
        self.assertEqual(
            str(duration),
            f"Duration: {self.course.code} - v1",
        )
