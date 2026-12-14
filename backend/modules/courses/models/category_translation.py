
import uuid

from django.db import models


class CategoryTranslation(models.Model):
    class Language(models.TextChoices):
        FARSI = "fa", "Persian"
        PASHTO = "ps", "Pashto"
        ENGLISH = "en", "English"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    category = models.ForeignKey(
        "courses.Category",
        on_delete=models.CASCADE,
        related_name="translations",
    )

    language = models.CharField(
        max_length=2,
        choices=Language.choices,
    )

    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=180)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_category_translation"
        ordering = ["language", "name"]
        verbose_name = "Category Translation"
        verbose_name_plural = "Category Translations"
        constraints = [
            models.UniqueConstraint(
                fields=["category", "language"],
                name="courses_category_language_unique",
            ),
            models.UniqueConstraint(
                fields=["language", "slug"],
                name="courses_category_lang_slug_unique",
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.language})"
