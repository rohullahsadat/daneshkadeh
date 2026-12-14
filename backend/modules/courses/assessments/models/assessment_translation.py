import uuid

from django.core.exceptions import ValidationError
from django.db import models


class AssessmentTranslation(models.Model):
    class Language(models.TextChoices):
        FARSI = "fa", "Persian"
        PASHTO = "ps", "Pashto"
        ENGLISH = "en", "English"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    assessment = models.ForeignKey(
        "courses.Assessment",
        on_delete=models.CASCADE,
        related_name="translations",
    )

    language = models.CharField(
        max_length=2,
        choices=Language.choices,
    )

    title = models.CharField(max_length=250)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_assessment_translation"
        ordering = ["language", "title"]

        constraints = [
            models.UniqueConstraint(
                fields=["assessment", "language"],
                name="courses_assessment_language_unique",
            ),
        ]

    def clean(self):
        super().clean()

        self.title = self.title.strip()

        if not self.title:
            raise ValidationError({
                "title": "Translation title cannot be empty."
            })

    def __str__(self):
        return f"{self.title} ({self.language})"