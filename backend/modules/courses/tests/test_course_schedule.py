
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from modules.courses.models import Category, Course, CourseSchedule


User = get_user_model()


class CourseScheduleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email="schedule@example.com",
            password="TestPassword123!",
        )
        cls.category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.user,
            category=cls.category,
            code="schedule-test-course",
        )

    def test_create_schedule(self):
        schedule = CourseSchedule.objects.create(course=self.course)
        self.assertIsNotNone(schedule.pk)

    def test_one_schedule_per_course(self):
        CourseSchedule.objects.create(course=self.course)

        with self.assertRaises(Exception):
            CourseSchedule.objects.create(course=self.course)

    def test_valid_enrollment_dates(self):
        now = timezone.now()
        schedule = CourseSchedule(
            course=self.course,
            enrollment_starts_at=now,
            enrollment_ends_at=now + timedelta(days=7),
        )
        schedule.full_clean()

    def test_invalid_enrollment_dates(self):
        now = timezone.now()
        schedule = CourseSchedule(
            course=self.course,
            enrollment_starts_at=now,
            enrollment_ends_at=now - timedelta(days=1),
        )

        with self.assertRaises(ValidationError):
            schedule.full_clean()

    def test_valid_course_dates(self):
        now = timezone.now()
        schedule = CourseSchedule(
            course=self.course,
            starts_at=now,
            ends_at=now + timedelta(days=30),
        )
        schedule.full_clean()

    def test_invalid_course_dates(self):
        now = timezone.now()
        schedule = CourseSchedule(
            course=self.course,
            starts_at=now,
            ends_at=now - timedelta(days=1),
        )

        with self.assertRaises(ValidationError):
            schedule.full_clean()

    def test_optional_dates_can_be_empty(self):
        schedule = CourseSchedule(course=self.course)
        schedule.full_clean()

    def test_scheduled_publication_can_be_set(self):
        schedule = CourseSchedule(
            course=self.course,
            scheduled_publication_at=timezone.now() + timedelta(days=1),
        )
        schedule.full_clean()
