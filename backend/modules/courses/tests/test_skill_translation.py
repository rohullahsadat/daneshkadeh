from django.db import IntegrityError, transaction
from django.test import TestCase
from modules.courses.models import Skill, SkillTranslation
class SkillTranslationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.skill = Skill.objects.create(code="python-programming")
    def create_translation(self, **kwargs):
        defaults = {
            "skill": self.skill,
            "language": "fa",
            "name": "برنامه‌نویسی پایتون",
        }
        defaults.update(kwargs)
        return SkillTranslation.objects.create(**defaults)
    def test_translation_can_be_created(self):
        translation = self.create_translation()
        self.assertEqual(translation.skill, self.skill)
        self.assertEqual(translation.language, "fa")
        self.assertEqual(translation.name, "برنامه‌نویسی پایتون")
    def test_translation_uses_uuid_primary_key(self):
        translation = self.create_translation()
        self.assertIsNotNone(translation.id)
        self.assertEqual(translation._meta.pk.get_internal_type(), "UUIDField")
    def test_supported_languages(self):
        self.assertEqual(
            {choice[0] for choice in SkillTranslation.Language.choices},
            {"fa", "ps", "en"},
        )
    def test_description_is_optional(self):
        translation = self.create_translation()
        self.assertEqual(translation.description, "")
    def test_created_at_and_updated_at_are_set_automatically(self):
        translation = self.create_translation()
        self.assertIsNotNone(translation.created_at)
        self.assertIsNotNone(translation.updated_at)
    def test_same_language_cannot_be_duplicated_for_skill(self):
        self.create_translation()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_translation(name="ترجمه تکراری")
    def test_same_language_can_be_used_for_different_skills(self):
        another_skill = Skill.objects.create(code="web-development")
        first = self.create_translation()
        second = self.create_translation(skill=another_skill)
        self.assertEqual(first.language, second.language)
        self.assertNotEqual(first.skill, second.skill)
    def test_deleting_skill_deletes_its_translations(self):
        self.create_translation()
        self.skill.delete()
        self.assertEqual(SkillTranslation.objects.count(), 0)
    def test_translations_are_ordered_by_language_and_name(self):
        alpha_skill = Skill.objects.create(code="alpha-skill")
        beta_skill = Skill.objects.create(code="beta-skill")
        pashto_skill = Skill.objects.create(code="pashto-skill")
        beta = self.create_translation(
            skill=beta_skill,
            language="en",
            name="Beta",
        )
        alpha = self.create_translation(
            skill=alpha_skill,
            language="en",
            name="Alpha",
        )
        pashto = self.create_translation(
            skill=pashto_skill,
            language="ps",
            name="Programming",
        )
        translations = list(SkillTranslation.objects.all())
        self.assertEqual(translations, [alpha, beta, pashto])
    def test_string_representation(self):
        translation = self.create_translation()
        self.assertEqual(
            str(translation),
            "برنامه‌نویسی پایتون (fa)",
        )
