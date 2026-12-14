from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone
from modules.courses.models import Category, Course, CourseInstructor
User = get_user_model()
class CourseInstructorTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            email="owner@example.com",
            password="TestPassword123!",
        )
        cls.instructor = User.objects.create_user(
            email="instructor@example.com",
            password="TestPassword123!",
        )
        cls.second_instructor = User.objects.create_user(
            email="second@example.com",
            password="TestPassword123!",
        )
        cls.category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.owner,
            category=cls.category,
            code="test-course",
        )
    def create_assignment(self, **kwargs):
        defaults = {
            "course": self.course,
            "instructor": self.instructor,
            "invited_by": self.owner,
        }
        defaults.update(kwargs)
        return CourseInstructor.objects.create(**defaults)
    def test_default_values(self):
        assignment = self.create_assignment()
        self.assertEqual(assignment.role, CourseInstructor.Role.CO_INSTRUCTOR)
        self.assertEqual(assignment.status, CourseInstructor.Status.INVITED)
        self.assertIsNone(assignment.accepted_at)
        self.assertIsNone(assignment.ended_at)
    def test_invitation_can_be_created(self):
        assignment = self.create_assignment()
        self.assertEqual(assignment.status, "invited")
        self.assertEqual(assignment.instructor, self.instructor)
    def test_invitation_can_be_accepted(self):
        assignment = self.create_assignment(
            status=CourseInstructor.Status.ACTIVE,
            accepted_at=timezone.now(),
        )
        self.assertEqual(assignment.status, "active")
        self.assertIsNotNone(assignment.accepted_at)
    def test_invitation_can_be_rejected(self):
        assignment = self.create_assignment(
            status=CourseInstructor.Status.REJECTED,
        )
        self.assertEqual(assignment.status, "rejected")
    def test_active_instructor_requires_accepted_at(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_assignment(
                    status=CourseInstructor.Status.ACTIVE,
                )
    def test_ended_instructor_requires_accepted_at(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_assignment(
                    status=CourseInstructor.Status.ENDED,
                    ended_at=timezone.now(),
                )
    def test_ended_instructor_requires_ended_at(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_assignment(
                    status=CourseInstructor.Status.ENDED,
                    accepted_at=timezone.now(),
                )
    def test_non_ended_status_cannot_have_ended_at(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_assignment(
                    ended_at=timezone.now(),
                )
    def test_duplicate_active_instructor_is_rejected(self):
        self.create_assignment()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_assignment()
    def test_same_instructor_can_be_assigned_to_another_course(self):
        second_course = Course.objects.create(
            owner=self.owner,
            category=self.category,
            code="second-course",
        )
        first = self.create_assignment()
        second = CourseInstructor.objects.create(
            course=second_course,
            instructor=self.instructor,
            invited_by=self.owner,
        )
        self.assertNotEqual(first.course_id, second.course_id)
    def test_only_one_active_lead_instructor_per_course(self):
        self.create_assignment(
            role=CourseInstructor.Role.LEAD,
            status=CourseInstructor.Status.ACTIVE,
            accepted_at=timezone.now(),
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_assignment(
                    instructor=self.second_instructor,
                    role=CourseInstructor.Role.LEAD,
                    status=CourseInstructor.Status.ACTIVE,
                    accepted_at=timezone.now(),
                )
    def test_multiple_active_co_instructors_are_allowed(self):
        first = self.create_assignment(
            status=CourseInstructor.Status.ACTIVE,
            accepted_at=timezone.now(),
        )
        second = self.create_assignment(
            instructor=self.second_instructor,
            status=CourseInstructor.Status.ACTIVE,
            accepted_at=timezone.now(),
        )
        self.assertEqual(first.status, "active")
        self.assertEqual(second.status, "active")
    def test_string_representation(self):
        assignment = self.create_assignment()
        self.assertEqual(
            str(assignment),
            f"{self.instructor.pk} - {self.course.code} (co_instructor)",
        )
