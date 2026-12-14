
from django.db import IntegrityError, transaction
from django.test import TestCase

from modules.courses.models import Category, CategoryTranslation


class CategoryTranslationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create()
        cls.second_category = Category.objects.create()

    def create_translation(
        self,
        category=None,
        language="fa",
        name="Programming",
        slug="programming",
    ):
        return CategoryTranslation.objects.create(
            category=category or self.category,
            language=language,
            name=name,
            slug=slug,
        )

    def test_translation_can_be_created_in_supported_languages(self):
        for language in ["fa", "ps", "en"]:
            translation = self.create_translation(
                language=language,
                slug=f"programming-{language}",
            )
            self.assertEqual(translation.language, language)

    def test_category_cannot_have_duplicate_translation_language(self):
        self.create_translation(language="fa")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_translation(
                    language="fa",
                    name="Another Name",
                    slug="another-name",
                )

    def test_slug_must_be_unique_within_same_language(self):
        self.create_translation(language="fa", slug="programming")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_translation(
                    category=self.second_category,
                    language="fa",
                    name="Development",
                    slug="programming",
                )

    def test_same_slug_is_allowed_in_different_languages(self):
        self.create_translation(language="fa", slug="programming")

        translation = self.create_translation(
            language="en",
            slug="programming",
        )

        self.assertEqual(translation.slug, "programming")

    def test_different_categories_can_have_different_translations(self):
        first = self.create_translation(
            language="fa",
            slug="programming",
        )

        second = self.create_translation(
            category=self.second_category,
            language="fa",
            name="Design",
            slug="design",
        )

        self.assertNotEqual(first.category_id, second.category_id)

    def test_translation_string_representation(self):
        translation = self.create_translation(
            language="fa",
            name="برنامه‌نویسی",
        )

        self.assertEqual(
            str(translation),
            "برنامه‌نویسی (fa)",
        )
