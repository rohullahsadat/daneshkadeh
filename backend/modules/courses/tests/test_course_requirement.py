from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseRequirement,
)
User = get_user_model()
class CourseRequirementTests(TestCase):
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
            code="main-course",
        )
        cls.required_course = Course.objects.create(
            owner=cls.user,
            category=cls.category,
            code="required-course",
        )
        cls.version = CourseVersion.objects.create(
            course=cls.course,
            version_number=1,
            created_by=cls.user,
        )
    def create_requirement(self, **kwargs):
        defaults = {
            "version": self.version,
            "required_course": self.required_course,
        }
        defaults.update(kwargs)
        return CourseRequirement.objects.create(**defaults)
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
    def test_requirement_can_be_created(self):
        requirement = self.create_requirement()
        self.assertEqual(requirement.version, self.version)
        self.assertEqual(
            requirement.required_course,
            self.required_course,
        )
    def test_default_is_mandatory(self):
        requirement = self.create_requirement()
        self.assertTrue(requirement.is_mandatory)
    def test_requirement_can_be_optional(self):
        requirement = self.create_requirement(is_mandatory=False)
        self.assertFalse(requirement.is_mandatory)
    def test_default_sort_order_is_zero(self):
        requirement = self.create_requirement()
        self.assertEqual(requirement.sort_order, 0)
    def test_sort_order_can_be_saved(self):
        requirement = self.create_requirement(sort_order=5)
        self.assertEqual(requirement.sort_order, 5)
    def test_requirement_can_be_updated_in_draft(self):
        requirement = self.create_requirement()
        requirement.is_mandatory = False
        requirement.sort_order = 3
        requirement.save()
        requirement.refresh_from_db()
        self.assertFalse(requirement.is_mandatory)
        self.assertEqual(requirement.sort_order, 3)
    def test_requirement_can_be_deleted_in_draft(self):
        requirement = self.create_requirement()
        requirement_id = requirement.id
        requirement.delete()
        self.assertFalse(
            CourseRequirement.objects.filter(id=requirement_id).exists()
        )
    def test_course_cannot_require_itself(self):
        with self.assertRaises(ValidationError):
            self.create_requirement(required_course=self.course)
    def test_duplicate_requirement_is_rejected(self):
        self.create_requirement()
        with self.assertRaises(ValidationError):
            self.create_requirement()
    def test_multiple_requirements_can_exist(self):
        another_course = Course.objects.create(
            owner=self.user,
            category=self.category,
            code="another-course",
        )
        self.create_requirement()
        self.create_requirement(
            required_course=another_course,
            sort_order=1,
        )
        self.assertEqual(
            CourseRequirement.objects.filter(version=self.version).count(),
            2,
        )
    def test_requirement_cannot_be_created_for_published_version(self):
        self.publish_version()
        with self.assertRaises(ValidationError):
            self.create_requirement()
    def test_requirement_cannot_be_updated_after_publication(self):
        requirement = self.create_requirement()
        self.publish_version()
        requirement.is_mandatory = False
        with self.assertRaises(ValidationError):
            requirement.save()
    def test_requirement_cannot_be_deleted_after_publication(self):
        requirement = self.create_requirement()
        self.publish_version()
        with self.assertRaises(ValidationError):
            requirement.delete()
    def test_requirement_cannot_be_created_for_rejected_version(self):
        self.reject_version()
        with self.assertRaises(ValidationError):
            self.create_requirement()
    def test_requirement_cannot_be_updated_after_rejection(self):
        requirement = self.create_requirement()
        self.reject_version()
        requirement.is_mandatory = False
        with self.assertRaises(ValidationError):
            requirement.save()
    def test_requirement_cannot_be_deleted_after_rejection(self):
        requirement = self.create_requirement()
        self.reject_version()
        with self.assertRaises(ValidationError):
            requirement.delete()
    def test_string_representation(self):
        requirement = self.create_requirement()
        self.assertEqual(
            str(requirement),
            "main-course - v1 requires required-course",
        )
