from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from modules.courses.models import Category, Course, CourseTag, Tag
User = get_user_model()
class CourseTagTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email="course-tag-owner@example.com",
            password="TestPassword123!",
        )
        cls.category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.user,
            category=cls.category,
            code="course-tag-test",
        )
        cls.other_course = Course.objects.create(
            owner=cls.user,
            category=cls.category,
            code="other-course-tag-test",
        )
        cls.tag = Tag.objects.create(code="python")
        cls.other_tag = Tag.objects.create(code="django")
    def test_course_tag_can_be_created(self):
        course_tag = CourseTag.objects.create(
            course=self.course,
            tag=self.tag,
        )
        self.assertEqual(course_tag.course, self.course)
        self.assertEqual(course_tag.tag, self.tag)
    def test_course_tag_uses_uuid_primary_key(self):
        course_tag = CourseTag.objects.create(
            course=self.course,
            tag=self.tag,
        )
        self.assertIsNotNone(course_tag.id)
    def test_created_at_is_set_automatically(self):
        course_tag = CourseTag.objects.create(
            course=self.course,
            tag=self.tag,
        )
        self.assertIsNotNone(course_tag.created_at)
    def test_same_tag_cannot_be_added_twice_to_course(self):
        CourseTag.objects.create(
            course=self.course,
            tag=self.tag,
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                CourseTag.objects.create(
                    course=self.course,
                    tag=self.tag,
                )
    def test_course_can_have_multiple_tags(self):
        CourseTag.objects.create(
            course=self.course,
            tag=self.tag,
        )
        CourseTag.objects.create(
            course=self.course,
            tag=self.other_tag,
        )
        self.assertEqual(self.course.course_tags.count(), 2)
    def test_same_tag_can_be_used_in_different_courses(self):
        CourseTag.objects.create(
            course=self.course,
            tag=self.tag,
        )
        CourseTag.objects.create(
            course=self.other_course,
            tag=self.tag,
        )
        self.assertEqual(self.tag.tag_courses.count(), 2)
    def test_deleting_course_deletes_course_tags(self):
        course_tag = CourseTag.objects.create(
            course=self.course,
            tag=self.tag,
        )
        self.course.delete()
        self.assertFalse(
            CourseTag.objects.filter(pk=course_tag.pk).exists()
        )
    def test_tag_cannot_be_deleted_while_used_by_course(self):
        CourseTag.objects.create(
            course=self.course,
            tag=self.tag,
        )
        with self.assertRaises(ProtectedError):
            self.tag.delete()
    def test_string_representation(self):
        course_tag = CourseTag.objects.create(
            course=self.course,
            tag=self.tag,
        )
        self.assertEqual(
            str(course_tag),
            "course-tag-test - python",
        )
