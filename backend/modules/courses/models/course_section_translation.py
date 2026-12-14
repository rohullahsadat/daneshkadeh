import uuid

from django.core.exceptions import ValidationError
from django.db import models


class CourseSectionTranslation(models.Model):
    class Language(models.TextChoices):
        FARSI = "fa", "Persian"
        PASHTO = "ps", "Pashto"
        ENGLISH = "en", "English"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    section = models.ForeignKey(
        "courses.CourseSection",
        on_delete=models.CASCADE,
        related_name="translations",
    )

    language = models.CharField(
        max_length=2,
        choices=Language.choices,
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_course_section_translation"
        ordering = ["language", "title"]

        constraints = [
            models.UniqueConstraint(
                fields=["section", "language"],
                name="courses_section_language_unique",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.section.version.status in {"published", "rejected"}:
            raise ValidationError(
                "Translations of published or rejected sections cannot be changed."
            )

        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.section.version.status in {"published", "rejected"}:
            raise ValidationError(
                "Translations of published or rejected sections cannot be deleted."
            )

        return super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.language})"