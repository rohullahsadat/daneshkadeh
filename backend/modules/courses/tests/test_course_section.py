
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseSection,
)

User = get_user_model()


class CourseSectionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email="section-owner@example.com",
            password="TestPassword123!",
        )

        cls.category = Category.objects.create()

        cls.course = Course.objects.create(
            owner=cls.user,
            category=cls.category,
            code="section-test-course",
        )

        cls.version = CourseVersion.objects.create(
            course=cls.course,
            version_number=1,
            created_by=cls.user,
        )

    def create_section(self, title="Introduction", sort_order=0):
        return CourseSection.objects.create(
            version=self.version,
            title=title,
            sort_order=sort_order,
        )

    def publish_version(self):
        self.version.status = CourseVersion.Status.IN_REVIEW
        self.version.save()

        self.version.status = CourseVersion.Status.APPROVED
        self.version.save()

        self.version.status = CourseVersion.Status.PUBLISHED
        self.version.published_at = timezone.now()
        self.version.save()

    def test_section_can_be_created(self):
        section = self.create_section()

        self.assertEqual(section.version, self.version)
        self.assertEqual(section.title, "Introduction")
        self.assertFalse(section.is_published)

    def test_multiple_sections_can_belong_to_same_version(self):
        first = self.create_section("Introduction", 1)
        second = self.create_section("Advanced Topics", 2)

        self.assertEqual(self.version.sections.count(), 2)
        self.assertEqual(first.version_id, second.version_id)

    def test_sections_are_ordered_by_sort_order(self):
        self.create_section("Advanced Topics", 3)
        self.create_section("Introduction", 1)
        self.create_section("Practice", 2)

        sections = list(self.version.sections.all())

        self.assertEqual(
            [section.title for section in sections],
            ["Introduction", "Practice", "Advanced Topics"],
        )

    def test_draft_section_can_be_updated(self):
        section = self.create_section()
        section.title = "Updated Introduction"
        section.save()

        section.refresh_from_db()
        self.assertEqual(section.title, "Updated Introduction")

    def test_draft_section_can_be_deleted(self):
        section = self.create_section()
        section.delete()

        self.assertFalse(
            CourseSection.objects.filter(pk=section.pk).exists()
        )

    def test_published_version_section_cannot_be_created(self):
        self.publish_version()

        with self.assertRaises(ValidationError):
            self.create_section("New Section")

    def test_published_version_section_cannot_be_updated(self):
        section = self.create_section()
        self.publish_version()

        section.title = "Changed Section"

        with self.assertRaises(ValidationError):
            section.save()

    def test_published_version_section_cannot_be_deleted(self):
        section = self.create_section()
        self.publish_version()

        with self.assertRaises(ValidationError):
            section.delete()

    def test_rejected_version_section_cannot_be_created(self):
        self.version.status = CourseVersion.Status.IN_REVIEW
        self.version.save()

        self.version.status = CourseVersion.Status.REJECTED
        self.version.save()

        with self.assertRaises(ValidationError):
            self.create_section("Rejected Section")
