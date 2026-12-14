
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from core.organizations.models import Organization
from modules.courses.models import Category, Course


User = get_user_model()


class CourseOwnershipTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email="course-owner@example.com",
            password="TestPassword123!",
        )

        cls.organization_owner = User.objects.create_user(
            email="organization-owner@example.com",
            password="TestPassword123!",
        )

        cls.organization = Organization.objects.create(
            name="Test Organization",
            slug="test-organization",
            owner=cls.organization_owner,
        )

        cls.category = Category.objects.create()

    def test_personal_course_can_be_created(self):
        course = Course.objects.create(
            owner=self.user,
            category=self.category,
            code="personal-course",
        )

        self.assertEqual(course.owner, self.user)
        self.assertIsNone(course.organization)

    def test_organization_course_can_be_created(self):
        course = Course.objects.create(
            organization=self.organization,
            category=self.category,
            code="organization-course",
        )

        self.assertEqual(course.organization, self.organization)
        self.assertIsNone(course.owner)

    def test_course_cannot_have_both_owners(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Course.objects.create(
                    owner=self.user,
                    organization=self.organization,
                    category=self.category,
                    code="both-owners",
                )

    def test_course_cannot_exist_without_owner(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Course.objects.create(
                    category=self.category,
                    code="no-owner",
                )

    def test_course_code_must_be_unique(self):
        Course.objects.create(
            owner=self.user,
            category=self.category,
            code="duplicate-course",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Course.objects.create(
                    owner=self.user,
                    category=self.category,
                    code="duplicate-course",
                )
