import uuid

from django.core.exceptions import ValidationError
from django.db import models


class CourseLanguage(models.Model):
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
        related_name="available_languages",
    )

    language = models.CharField(
        max_length=2,
        choices=Language.choices,
    )

    has_audio = models.BooleanField(default=False)
    has_subtitles = models.BooleanField(default=False)
    has_transcript = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_course_language"
        ordering = ["language"]

        constraints = [
            models.UniqueConstraint(
                fields=["version", "language"],
                name="courses_version_delivery_lang_unique",
            ),
        ]

        indexes = [
            models.Index(
                fields=["version", "language"],
                name="courses_version_lang_idx",
            ),
        ]

    def _ensure_version_editable(self):
        if self.version.status in ("published", "rejected"):
            raise ValidationError(
                "Languages cannot be changed for published or rejected versions."
            )

    def save(self, *args, **kwargs):
        self._ensure_version_editable()
        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        self._ensure_version_editable()
        super().delete(*args, **kwargs)

    def __str__(self):
        return (
            f"{self.version.course.code} "
            f"- v{self.version.version_number} "
            f"- {self.language}"
        )