from django.core.exceptions import ValidationError
from django.test import TestCase
from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseAuditLog,
)
class CourseAuditLogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        cls.user = User.objects.create_user(
            email="course-audit-owner@example.com",
            password="TestPassword123!",
        )
        category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="course-audit-course",
        )
        cls.version = CourseVersion.objects.create(
            course=cls.course,
            version_number=1,
            created_by=cls.user,
        )
        cls.another_course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="another-audit-course",
        )
    def create_log(self, **kwargs):
        defaults = {
            "course": self.course,
            "version": self.version,
            "actor": self.user,
            "action": CourseAuditLog.Action.CREATED,
        }
        defaults.update(kwargs)
        return CourseAuditLog.objects.create(**defaults)
    def test_audit_log_can_be_created(self):
        log = self.create_log()
        self.assertEqual(log.course, self.course)
        self.assertEqual(log.version, self.version)
        self.assertEqual(log.actor, self.user)
    def test_all_actions_can_be_used(self):
        for action in CourseAuditLog.Action.values:
            log = self.create_log(action=action)
            self.assertEqual(log.action, action)
    def test_changes_can_be_saved(self):
        changes = {
            "title": {
                "old": "Old title",
                "new": "New title",
            }
        }
        log = self.create_log(changes=changes)
        self.assertEqual(log.changes, changes)
    def test_changes_default_to_empty_dictionary(self):
        log = self.create_log()
        self.assertEqual(log.changes, {})
    def test_non_dictionary_changes_are_rejected(self):
        with self.assertRaises(ValidationError):
            self.create_log(changes=["invalid"])
    def test_version_can_be_optional(self):
        log = self.create_log(version=None)
        self.assertIsNone(log.version)
    def test_version_must_belong_to_same_course(self):
        with self.assertRaises(ValidationError):
            self.create_log(course=self.another_course)
    def test_ip_address_can_be_saved(self):
        log = self.create_log(ip_address="192.0.2.10")
        self.assertEqual(log.ip_address, "192.0.2.10")
    def test_invalid_ip_address_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.create_log(ip_address="invalid-ip")
    def test_description_can_be_saved(self):
        log = self.create_log(description="Course was created.")
        self.assertEqual(log.description, "Course was created.")
    def test_audit_log_cannot_be_updated(self):
        log = self.create_log()
        log.description = "Changed description."
        with self.assertRaises(ValidationError):
            log.save()
    def test_audit_log_cannot_be_deleted(self):
        log = self.create_log()
        with self.assertRaises(ValidationError):
            log.delete()
        self.assertTrue(
            CourseAuditLog.objects.filter(pk=log.pk).exists()
        )
    def test_audit_logs_are_ordered_by_newest_first(self):
        first = self.create_log(description="First log")
        second = self.create_log(description="Second log")
        logs = list(CourseAuditLog.objects.all())
        self.assertEqual(logs[0], second)
        self.assertEqual(logs[1], first)
    def test_string_representation(self):
        log = self.create_log()
        self.assertEqual(
            str(log),
            f"{self.course.code} - {CourseAuditLog.Action.CREATED}",
        )
