from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from modules.courses.models import Category, Course, CourseInternalNote
User = get_user_model()
class CourseInternalNoteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(
            email="author@example.com",
            password="TestPassword123!",
        )
        cls.category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.author,
            category=cls.category,
            code="test-course",
        )
    def create_note(self, **kwargs):
        defaults = {
            "course": self.course,
            "author": self.author,
            "note": "Internal review note.",
        }
        defaults.update(kwargs)
        return CourseInternalNote.objects.create(**defaults)
    def test_default_values(self):
        note = self.create_note()
        self.assertFalse(note.is_important)
        self.assertIsNotNone(note.created_at)
        self.assertIsNotNone(note.updated_at)
    def test_note_can_be_created(self):
        note = self.create_note()
        self.assertEqual(note.note, "Internal review note.")
        self.assertEqual(note.course, self.course)
        self.assertEqual(note.author, self.author)
    def test_important_note_can_be_created(self):
        note = self.create_note(is_important=True)
        self.assertTrue(note.is_important)
    def test_empty_note_is_invalid(self):
        note = CourseInternalNote(
            course=self.course,
            author=self.author,
            note="",
        )
        with self.assertRaises(ValidationError):
            note.full_clean()
    def test_whitespace_only_note_is_invalid(self):
        note = CourseInternalNote(
            course=self.course,
            author=self.author,
            note="   \n  ",
        )
        with self.assertRaises(ValidationError):
            note.full_clean()
    def test_note_can_be_updated(self):
        note = self.create_note()
        note.note = "Updated internal note."
        note.save()
        note.refresh_from_db()
        self.assertEqual(note.note, "Updated internal note.")
    def test_note_importance_can_be_updated(self):
        note = self.create_note()
        note.is_important = True
        note.save()
        note.refresh_from_db()
        self.assertTrue(note.is_important)
    def test_note_can_be_deleted(self):
        note = self.create_note()
        note_id = note.id
        note.delete()
        self.assertFalse(
            CourseInternalNote.objects.filter(id=note_id).exists()
        )
    def test_multiple_notes_can_exist_for_course(self):
        first = self.create_note()
        second = self.create_note(note="Second internal note.")
        self.assertEqual(
            CourseInternalNote.objects.filter(course=self.course).count(),
            2,
        )
        self.assertNotEqual(first.id, second.id)
    def test_string_representation(self):
        note = self.create_note()
        self.assertEqual(
            str(note),
            f"Internal note: {self.course.code}",
        )
