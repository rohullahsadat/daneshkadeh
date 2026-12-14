
import uuid

from django.core.exceptions import ValidationError
from django.db import models


class CourseTranslation(models.Model):
    class Language(models.TextChoices):
        FARSI = "fa", "Persian"
        PASHTO = "ps", "Pashto"
        ENGLISH = "en", "English"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="translations",
    )

    language = models.CharField(
        max_length=2,
        choices=Language.choices,
    )

    title = models.CharField(max_length=250)
    subtitle = models.CharField(max_length=300, blank=True)
    description = models.TextField()

    learning_objectives = models.JSONField(
        default=list,
        blank=True,
    )

    target_audience = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_course_translation"
        ordering = ["language", "title"]

        constraints = [
            models.UniqueConstraint(
                fields=["version", "language"],
                name="courses_version_language_unique",
            ),
        ]

        indexes = [
            models.Index(
                fields=["version", "language"],
                name="courses_translation_lookup_idx",
            ),
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"

    def save(self, *args, **kwargs):
        if self.version.status in {
            "published",
            "rejected",
        }:
            if not self._state.adding:
                raise ValidationError(
                    "Translations of published or rejected versions are immutable."
                )

            raise ValidationError(
                "Cannot add translations to published or rejected versions."
            )

        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.version.status in {
            "published",
            "rejected",
        }:
            raise ValidationError(
                "Translations of published or rejected versions cannot be deleted."
            )

        return super().delete(*args, **kwargs)
