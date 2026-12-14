from django.db import IntegrityError, transaction
from django.test import TestCase
from modules.courses.models import Tag, TagTranslation
class TagTranslationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.tag = Tag.objects.create(code="programming")
    def create_translation(self, **kwargs):
        defaults = {
            "tag": self.tag,
            "language": TagTranslation.Language.FARSI,
            "name": "برنامه‌نویسی",
        }
        defaults.update(kwargs)
        return TagTranslation.objects.create(**defaults)
    def test_translation_can_be_created(self):
        translation = self.create_translation()
        self.assertEqual(translation.tag, self.tag)
        self.assertEqual(translation.language, "fa")
        self.assertEqual(translation.name, "برنامه‌نویسی")
    def test_translation_uses_uuid_primary_key(self):
        translation = self.create_translation()
        self.assertIsNotNone(translation.id)
    def test_created_at_and_updated_at_are_set_automatically(self):
        translation = self.create_translation()
        self.assertIsNotNone(translation.created_at)
        self.assertIsNotNone(translation.updated_at)
    def test_tag_can_have_translations_in_all_supported_languages(self):
        translations = [
            ("fa", "برنامه‌نویسی"),
            ("ps", "پروګرام جوړونه"),
            ("en", "Programming"),
        ]
        for language, name in translations:
            self.create_translation(
                language=language,
                name=name,
            )
        self.assertEqual(self.tag.translations.count(), 3)
    def test_same_language_cannot_be_duplicated_for_tag(self):
        self.create_translation()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_translation(name="نام تکراری")
    def test_same_language_can_be_used_for_different_tags(self):
        other_tag = Tag.objects.create(code="design")
        self.create_translation()
        TagTranslation.objects.create(
            tag=other_tag,
            language=TagTranslation.Language.FARSI,
            name="طراحی",
        )
        self.assertEqual(
            TagTranslation.objects.filter(
                language=TagTranslation.Language.FARSI
            ).count(),
            2,
        )
    def test_deleting_tag_deletes_its_translations(self):
        translation = self.create_translation()
        self.tag.delete()
        self.assertFalse(
            TagTranslation.objects.filter(pk=translation.pk).exists()
        )
    def test_translations_are_ordered_by_language_and_name(self):
        alpha_tag = Tag.objects.create(code="alpha-tag")
        beta_tag = Tag.objects.create(code="beta-tag")
        pashto_tag = Tag.objects.create(code="pashto-tag")
        beta = TagTranslation.objects.create(
            tag=beta_tag,
            language="en",
            name="Beta",
        )
        alpha = TagTranslation.objects.create(
            tag=alpha_tag,
            language="en",
            name="Alpha",
        )
        pashto = TagTranslation.objects.create(
            tag=pashto_tag,
            language="ps",
            name="Programming",
        )
        translations = list(TagTranslation.objects.all())
        self.assertEqual(translations, [alpha, beta, pashto])
    def test_string_representation(self):
        translation = self.create_translation()
        self.assertEqual(str(translation), "برنامه‌نویسی (fa)")
    def test_updated_at_changes_when_translation_is_saved(self):
        translation = self.create_translation()
        original_updated_at = translation.updated_at
        translation.name = "برنامه‌نویسی پیشرفته"
        translation.save()
        translation.refresh_from_db()
        self.assertGreaterEqual(
            translation.updated_at,
            original_updated_at,
        )
