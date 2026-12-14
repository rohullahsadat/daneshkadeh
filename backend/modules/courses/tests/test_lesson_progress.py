from datetime import timedelta
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseSection,
    CourseLesson,
    LessonProgress,
)
class LessonProgressTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        cls.user = User.objects.create_user(
            email="lesson-progress-owner@example.com",
            password="TestPassword123!",
        )
        category = Category.objects.create()
        course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="lesson-progress-course",
        )
        version = CourseVersion.objects.create(
            course=course,
            version_number=1,
            created_by=cls.user,
        )
        section = CourseSection.objects.create(
            version=version,
            title="Introduction",
        )
        cls.lesson = CourseLesson.objects.create(
            section=section,
            title="Introduction lesson",
        )
    def create_progress(self, **kwargs):
        defaults = {
            "lesson": self.lesson,
            "student": self.user,
        }
        defaults.update(kwargs)
        return LessonProgress.objects.create(**defaults)
    def test_progress_can_be_created(self):
        progress = self.create_progress()
        self.assertEqual(progress.status, LessonProgress.Status.NOT_STARTED)
        self.assertEqual(progress.progress_percent, 0)
        self.assertEqual(progress.last_position_seconds, 0)
    def test_default_status_is_not_started(self):
        progress = self.create_progress()
        self.assertEqual(
            progress.status,
            LessonProgress.Status.NOT_STARTED,
        )
    def test_all_statuses_can_be_used(self):
        for status in LessonProgress.Status.values:
            lesson = CourseLesson.objects.create(
                section=self.lesson.section,
                title=f"Lesson {status}",
            )
            progress_data = {
                "lesson": lesson,
                "status": status,
            }
            if status == LessonProgress.Status.COMPLETED:
                progress_data["progress_percent"] = 100
                progress_data["completed_at"] = timezone.now()
            progress = self.create_progress(**progress_data)
            self.assertEqual(progress.status, status)
    def test_progress_percent_can_be_updated(self):
        progress = self.create_progress(
            status=LessonProgress.Status.IN_PROGRESS,
            progress_percent=50,
        )
        self.assertEqual(progress.progress_percent, 50)
    def test_progress_percent_cannot_exceed_100(self):
        with self.assertRaises(ValidationError):
            self.create_progress(progress_percent=101)
    def test_completed_lesson_requires_100_percent(self):
        with self.assertRaises(ValidationError):
            self.create_progress(
                status=LessonProgress.Status.COMPLETED,
                progress_percent=80,
                completed_at=timezone.now(),
            )
    def test_completed_lesson_requires_completion_date(self):
        with self.assertRaises(ValidationError):
            self.create_progress(
                status=LessonProgress.Status.COMPLETED,
                progress_percent=100,
            )
    def test_100_percent_progress_requires_completed_status(self):
        with self.assertRaises(ValidationError):
            self.create_progress(
                status=LessonProgress.Status.IN_PROGRESS,
                progress_percent=100,
            )
    def test_non_completed_lesson_cannot_have_completion_date(self):
        with self.assertRaises(ValidationError):
            self.create_progress(
                status=LessonProgress.Status.IN_PROGRESS,
                progress_percent=50,
                completed_at=timezone.now(),
            )
    def test_completed_lesson_can_be_created(self):
        started_at = timezone.now() - timedelta(minutes=10)
        completed_at = timezone.now()
        progress = self.create_progress(
            status=LessonProgress.Status.COMPLETED,
            progress_percent=100,
            started_at=started_at,
            completed_at=completed_at,
        )
        self.assertEqual(progress.progress_percent, 100)
        self.assertEqual(progress.status, LessonProgress.Status.COMPLETED)
    def test_completion_date_cannot_be_before_start_date(self):
        started_at = timezone.now()
        completed_at = started_at - timedelta(minutes=5)
        with self.assertRaises(ValidationError):
            self.create_progress(
                status=LessonProgress.Status.COMPLETED,
                progress_percent=100,
                started_at=started_at,
                completed_at=completed_at,
            )
    def test_last_position_can_be_saved(self):
        progress = self.create_progress(
            status=LessonProgress.Status.IN_PROGRESS,
            progress_percent=30,
            last_position_seconds=120,
        )
        self.assertEqual(progress.last_position_seconds, 120)
    def test_student_cannot_have_duplicate_lesson_progress(self):
        self.create_progress()
        with self.assertRaises(ValidationError):
            self.create_progress()
    def test_different_students_can_have_separate_progress(self):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        another_student = User.objects.create_user(
            email="another-student@example.com",
            password="TestPassword123!",
        )
        progress = self.create_progress(student=another_student)
        self.assertEqual(progress.student, another_student)
    def test_progress_can_be_updated(self):
        progress = self.create_progress(
            status=LessonProgress.Status.IN_PROGRESS,
            progress_percent=25,
        )
        progress.progress_percent = 60
        progress.last_position_seconds = 180
        progress.save()
        progress.refresh_from_db()
        self.assertEqual(progress.progress_percent, 60)
        self.assertEqual(progress.last_position_seconds, 180)
    def test_progress_can_be_completed_after_starting(self):
        progress = self.create_progress(
            status=LessonProgress.Status.IN_PROGRESS,
            progress_percent=90,
            started_at=timezone.now() - timedelta(minutes=10),
        )
        progress.status = LessonProgress.Status.COMPLETED
        progress.progress_percent = 100
        progress.completed_at = timezone.now()
        progress.save()
        progress.refresh_from_db()
        self.assertEqual(progress.status, LessonProgress.Status.COMPLETED)
        self.assertEqual(progress.progress_percent, 100)

