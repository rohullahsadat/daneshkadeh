import uuid

from django.core.exceptions import ValidationError
from django.db import models


class LessonContent(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    lesson = models.OneToOneField(
        "courses.CourseLesson",
        on_delete=models.CASCADE,
        related_name="content",
    )

    body = models.TextField(blank=True)
    transcript = models.TextField(blank=True)
    additional_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_lesson_content"

    def save(self, *args, **kwargs):
        version_status = self.lesson.section.version.status

        if version_status in {"published", "rejected"}:
            raise ValidationError(
                "Content of lessons in published or rejected versions is immutable."
            )

        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        version_status = self.lesson.section.version.status

        if version_status in {"published", "rejected"}:
            raise ValidationError(
                "Content of lessons in published or rejected versions cannot be deleted."
            )

        return super().delete(*args, **kwargs)

    def __str__(self):
        return f"Content: {self.lesson.title}"