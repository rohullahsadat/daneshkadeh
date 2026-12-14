import uuid

from django.core.exceptions import ValidationError
from django.db import models


class CourseLessonTranslation(models.Model):
    class Language(models.TextChoices):
        FARSI = "fa", "Persian"
        PASHTO = "ps", "Pashto"
        ENGLISH = "en", "English"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    lesson = models.ForeignKey(
        "courses.CourseLesson",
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
        db_table = "courses_course_lesson_translation"
        ordering = ["language", "title"]

        constraints = [
            models.UniqueConstraint(
                fields=["lesson", "language"],
                name="courses_lesson_language_unique",
            ),
        ]

    def save(self, *args, **kwargs):
        version_status = self.lesson.section.version.status

        if version_status in {"published", "rejected"}:
            raise ValidationError(
                "Translations of lessons in published or rejected versions are immutable."
            )

        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        version_status = self.lesson.section.version.status

        if version_status in {"published", "rejected"}:
            raise ValidationError(
                "Translations of lessons in published or rejected versions cannot be deleted."
            )

        return super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.language})"