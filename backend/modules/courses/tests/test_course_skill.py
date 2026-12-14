
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    Skill,
    CourseSkill,
)


User = get_user_model()


class CourseSkillTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email="course-skill-owner@example.com",
            password="TestPassword123!",
        )

        cls.category = Category.objects.create()

        cls.course = Course.objects.create(
            owner=cls.user,
            category=cls.category,
            code="course-skill-test",
        )

    def create_version(self, version_number=1):
        return CourseVersion.objects.create(
            course=self.course,
            version_number=version_number,
            created_by=self.user,
        )

    def create_skill(self, code="python"):
        return Skill.objects.create(code=code)

    def test_create_course_skill(self):
        version = self.create_version()
        skill = self.create_skill()

        course_skill = CourseSkill.objects.create(
            version=version,
            skill=skill,
        )

        self.assertIsNotNone(course_skill.pk)
        self.assertFalse(course_skill.is_primary)
        self.assertEqual(course_skill.sort_order, 0)

    def test_skill_must_be_unique_per_version(self):
        version = self.create_version()
        skill = self.create_skill()

        CourseSkill.objects.create(
            version=version,
            skill=skill,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                CourseSkill.objects.create(
                    version=version,
                    skill=skill,
                )

    def test_different_skills_can_belong_to_same_version(self):
        version = self.create_version()

        first_skill = self.create_skill("python")
        second_skill = self.create_skill("django")

        CourseSkill.objects.create(
            version=version,
            skill=first_skill,
        )
        CourseSkill.objects.create(
            version=version,
            skill=second_skill,
        )

        self.assertEqual(
            CourseSkill.objects.filter(version=version).count(),
            2,
        )

    def test_only_one_primary_skill_per_version(self):
        version = self.create_version()

        first_skill = self.create_skill("python")
        second_skill = self.create_skill("django")

        CourseSkill.objects.create(
            version=version,
            skill=first_skill,
            is_primary=True,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                CourseSkill.objects.create(
                    version=version,
                    skill=second_skill,
                    is_primary=True,
                )

    def test_multiple_non_primary_skills_are_allowed(self):
        version = self.create_version()

        for code in ["python", "django", "sql"]:
            CourseSkill.objects.create(
                version=version,
                skill=self.create_skill(code),
                is_primary=False,
            )

        self.assertEqual(
            CourseSkill.objects.filter(
                version=version,
                is_primary=False,
            ).count(),
            3,
        )

    def test_different_versions_can_use_same_skill(self):
        first_version = self.create_version(version_number=1)
        second_version = self.create_version(version_number=2)
        skill = self.create_skill()

        CourseSkill.objects.create(
            version=first_version,
            skill=skill,
        )
        CourseSkill.objects.create(
            version=second_version,
            skill=skill,
        )

        self.assertEqual(
            CourseSkill.objects.filter(skill=skill).count(),
            2,
        )

    def test_skills_are_ordered_by_sort_order(self):
        version = self.create_version()

        first_skill = self.create_skill("python")
        second_skill = self.create_skill("django")
        third_skill = self.create_skill("sql")

        CourseSkill.objects.create(
            version=version,
            skill=first_skill,
            sort_order=3,
        )
        CourseSkill.objects.create(
            version=version,
            skill=second_skill,
            sort_order=1,
        )
        CourseSkill.objects.create(
            version=version,
            skill=third_skill,
            sort_order=2,
        )

        ordered_skills = list(
            CourseSkill.objects.filter(version=version)
        )

        self.assertEqual(
            [item.sort_order for item in ordered_skills],
            [1, 2, 3],
        )

    def test_skill_cannot_be_deleted_while_referenced(self):
        version = self.create_version()
        skill = self.create_skill()

        CourseSkill.objects.create(
            version=version,
            skill=skill,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                skill.delete()
