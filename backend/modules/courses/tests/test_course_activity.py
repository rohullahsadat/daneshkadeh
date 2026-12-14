from datetime import timedelta
from django.core.exceptions import ValidationError
from django.test import TestCase
from modules.courses.models import (
    Category,
    Course,
    CourseActivity,
)
class CourseActivityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        cls.user = User.objects.create_user(
            email="course-activity-owner@example.com",
            password="TestPassword123!",
        )
        category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="course-activity-course",
        )
    def create_activity(self, **kwargs):
        defaults = {
            "course": self.course,
            "actor": self.user,
            "activity_type": CourseActivity.ActivityType.CREATED,
        }
        defaults.update(kwargs)
        return CourseActivity.objects.create(**defaults)
    def test_activity_can_be_created(self):
        activity = self.create_activity()
        self.assertEqual(activity.course, self.course)
        self.assertEqual(activity.actor, self.user)
    def test_all_activity_types_can_be_used(self):
        for activity_type in CourseActivity.ActivityType.values:
            activity = self.create_activity(
                activity_type=activity_type,
            )
            self.assertEqual(activity.activity_type, activity_type)
    def test_description_can_be_saved(self):
        activity = self.create_activity(
            description="Course was created."
        )
        self.assertEqual(activity.description, "Course was created.")
    def test_metadata_can_be_saved(self):
        metadata = {
            "version": 1,
            "source": "instructor_dashboard",
        }
        activity = self.create_activity(metadata=metadata)
        self.assertEqual(activity.metadata, metadata)
    def test_metadata_defaults_to_empty_dictionary(self):
        activity = self.create_activity()
        self.assertEqual(activity.metadata, {})
    def test_non_dictionary_metadata_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.create_activity(metadata=["invalid"])
    def test_activity_can_be_created_for_another_course(self):
        another_course = Course.objects.create(
            owner=self.user,
            category=self.course.category,
            code="another-activity-course",
        )
        activity = self.create_activity(course=another_course)
        self.assertEqual(activity.course, another_course)
    def test_activity_can_be_created_by_another_actor(self):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        another_user = User.objects.create_user(
            email="another-activity-actor@example.com",
            password="TestPassword123!",
        )
        activity = self.create_activity(actor=another_user)
        self.assertEqual(activity.actor, another_user)
    def test_activity_cannot_be_updated(self):
        activity = self.create_activity()
        activity.description = "Changed description."
        with self.assertRaises(ValidationError):
            activity.save()
    def test_activity_cannot_be_deleted(self):
        activity = self.create_activity()
        with self.assertRaises(ValidationError):
            activity.delete()
        self.assertTrue(
            CourseActivity.objects.filter(pk=activity.pk).exists()
        )
    def test_activity_string_representation(self):
        activity = self.create_activity()
        self.assertEqual(
            str(activity),
            f"{self.course.code} - {CourseActivity.ActivityType.CREATED}",
        )
    def test_activities_are_ordered_by_newest_first(self):
        first = self.create_activity(
            description="First activity"
        )
        second = self.create_activity(
            description="Second activity"
        )
        CourseActivity.objects.filter(pk=second.pk).update(
            created_at=first.created_at + timedelta(seconds=1)
        )
        activities = list(CourseActivity.objects.all())
        self.assertEqual(activities[0], second)
        self.assertEqual(activities[1], first)
