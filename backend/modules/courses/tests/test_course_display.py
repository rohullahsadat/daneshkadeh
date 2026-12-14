from django.core.exceptions import ValidationError
from django.test import TestCase
from modules.courses.models import Category, Course, CourseDisplay
class CourseDisplayTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        cls.user = User.objects.create_user(
            email="display-owner@example.com",
            password="TestPassword123!",
        )
        category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.user,
            category=category,
            code="display-course",
        )
    def create_display(self, **kwargs):
        defaults = {"course": self.course}
        defaults.update(kwargs)
        return CourseDisplay.objects.create(**defaults)
    def test_default_display_settings(self):
        display = self.create_display()
        self.assertFalse(display.is_featured)
        self.assertTrue(display.is_visible)
        self.assertFalse(display.show_on_homepage)
        self.assertEqual(display.sort_order, 0)
        self.assertEqual(display.homepage_priority, 0)
    def test_course_can_be_featured(self):
        display = self.create_display(is_featured=True)
        self.assertTrue(display.is_featured)
    def test_course_can_be_shown_on_homepage(self):
        display = self.create_display(show_on_homepage=True)
        self.assertTrue(display.show_on_homepage)
    def test_course_can_be_hidden(self):
        display = self.create_display(is_visible=False)
        self.assertFalse(display.is_visible)
    def test_hidden_course_cannot_be_featured(self):
        with self.assertRaises(ValidationError):
            self.create_display(
                is_visible=False,
                is_featured=True,
            )
    def test_hidden_course_cannot_be_shown_on_homepage(self):
        with self.assertRaises(ValidationError):
            self.create_display(
                is_visible=False,
                show_on_homepage=True,
            )
    def test_hidden_course_cannot_have_promotional_settings(self):
        with self.assertRaises(ValidationError):
            self.create_display(
                is_visible=False,
                is_featured=True,
                show_on_homepage=True,
            )
    def test_sort_order_can_be_saved(self):
        display = self.create_display(sort_order=10)
        self.assertEqual(display.sort_order, 10)
    def test_homepage_priority_can_be_saved(self):
        display = self.create_display(
            show_on_homepage=True,
            homepage_priority=5,
        )
        self.assertEqual(display.homepage_priority, 5)
    def test_display_settings_are_one_to_one_with_course(self):
        self.create_display()
        with self.assertRaises(ValidationError):
            self.create_display()
    def test_display_settings_can_be_updated(self):
        display = self.create_display()
        display.is_featured = True
        display.show_on_homepage = True
        display.save()
        display.refresh_from_db()
        self.assertTrue(display.is_featured)
        self.assertTrue(display.show_on_homepage)
    def test_display_settings_can_be_deleted(self):
        display = self.create_display()
        display_id = display.pk
        display.delete()
        self.assertFalse(
            CourseDisplay.objects.filter(pk=display_id).exists()
        )
    def test_string_representation(self):
        display = self.create_display()
        self.assertEqual(
            str(display),
            f"Display: {self.course.code}",
        )
