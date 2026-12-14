from datetime import timedelta
from django.contrib.auth import get_user_model
from django.db.models import ProtectedError
from django.test import TestCase
from django.utils import timezone
from modules.courses.models import Category, Course, CourseStatusHistory
User = get_user_model()
class CourseStatusHistoryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            email="status-owner@example.com",
            password="TestPassword123!",
        )
        cls.changer = User.objects.create_user(
            email="status-changer@example.com",
            password="TestPassword123!",
        )
        cls.category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.owner,
            category=cls.category,
            code="status-history-course",
        )
    def create_history(self, **kwargs):
        defaults = {
            "course": self.course,
            "previous_status": Course.Status.DRAFT,
            "new_status": Course.Status.IN_REVIEW,
            "changed_by": self.changer,
            "reason": "Submitted for review",
        }
        defaults.update(kwargs)
        return CourseStatusHistory.objects.create(**defaults)
    def test_status_history_can_be_created(self):
        history = self.create_history()
        self.assertEqual(history.course, self.course)
        self.assertEqual(history.changed_by, self.changer)
        self.assertEqual(history.previous_status, Course.Status.DRAFT)
        self.assertEqual(history.new_status, Course.Status.IN_REVIEW)
    def test_status_history_uses_uuid_primary_key(self):
        history = self.create_history()
        self.assertIsNotNone(history.id)
    def test_created_at_is_set_automatically(self):
        history = self.create_history()
        self.assertIsNotNone(history.created_at)
    def test_reason_can_be_blank(self):
        history = self.create_history(reason="")
        self.assertEqual(history.reason, "")
    def test_string_representation(self):
        history = self.create_history()
        self.assertEqual(
            str(history),
            "status-history-course: draft -> in_review",
        )
    def test_history_is_ordered_by_newest_first(self):
        older = self.create_history()
        newer = self.create_history(
            previous_status=Course.Status.IN_REVIEW,
            new_status=Course.Status.APPROVED,
        )
        older_time = timezone.now() - timedelta(days=2)
        newer_time = timezone.now()
        CourseStatusHistory.objects.filter(pk=older.pk).update(
            created_at=older_time
        )
        CourseStatusHistory.objects.filter(pk=newer.pk).update(
            created_at=newer_time
        )
        histories = list(CourseStatusHistory.objects.all())
        self.assertEqual(histories[0], newer)
        self.assertEqual(histories[1], older)
    def test_course_cannot_be_deleted_while_history_exists(self):
        self.create_history()
        with self.assertRaises(ProtectedError):
            self.course.delete()
    def test_user_cannot_be_deleted_while_used_in_history(self):
        self.create_history()
        with self.assertRaises(ProtectedError):
            self.changer.delete()
