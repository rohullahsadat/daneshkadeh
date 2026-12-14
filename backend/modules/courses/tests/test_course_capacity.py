from django.core.exceptions import ValidationError
from django.test import TestCase
from modules.courses.models import Category, Course, CourseCapacity
class CourseCapacityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        cls.user = User.objects.create_user(
            email="capacity-owner@example.com",
            password="TestPassword123!",
        )
        category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="capacity-course",
        )
    def create_capacity(self, **kwargs):
        defaults = {"course": self.course}
        defaults.update(kwargs)
        return CourseCapacity.objects.create(**defaults)
    def test_unlimited_capacity_can_be_created(self):
        capacity = self.create_capacity()
        self.assertFalse(capacity.is_limited)
        self.assertIsNone(capacity.maximum_students)
    def test_limited_capacity_can_be_created(self):
        capacity = self.create_capacity(
            is_limited=True,
            maximum_students=100,
        )
        self.assertEqual(capacity.maximum_students, 100)
    def test_waitlist_can_be_enabled_for_limited_capacity(self):
        capacity = self.create_capacity(
            is_limited=True,
            maximum_students=50,
            waitlist_enabled=True,
        )
        self.assertTrue(capacity.waitlist_enabled)
    def test_waitlist_cannot_be_enabled_for_unlimited_capacity(self):
        with self.assertRaises(ValidationError):
            self.create_capacity(waitlist_enabled=True)
    def test_limited_capacity_requires_maximum_students(self):
        with self.assertRaises(ValidationError):
            self.create_capacity(is_limited=True)
    def test_limited_capacity_requires_positive_maximum_students(self):
        with self.assertRaises(ValidationError):
            self.create_capacity(
                is_limited=True,
                maximum_students=0,
            )
    def test_unlimited_capacity_rejects_maximum_students(self):
        with self.assertRaises(ValidationError):
            self.create_capacity(maximum_students=100)
    def test_capacity_is_one_to_one_with_course(self):
        self.create_capacity()
        with self.assertRaises(ValidationError):
            self.create_capacity()
    def test_capacity_can_be_updated(self):
        capacity = self.create_capacity()
        capacity.is_limited = True
        capacity.maximum_students = 75
        capacity.save()
        capacity.refresh_from_db()
        self.assertTrue(capacity.is_limited)
        self.assertEqual(capacity.maximum_students, 75)
    def test_capacity_can_be_deleted(self):
        capacity = self.create_capacity()
        capacity_id = capacity.pk
        capacity.delete()
        self.assertFalse(
            CourseCapacity.objects.filter(pk=capacity_id).exists()
        )
    def test_string_representation(self):
        capacity = self.create_capacity()
        self.assertEqual(
            str(capacity),
            f"Capacity: {self.course.code}",
        )
