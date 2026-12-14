import uuid

from django.core.exceptions import ValidationError
from django.db import models


class LessonMedia(models.Model):
    class MediaType(models.TextChoices):
        VIDEO = "video", "Video"
        AUDIO = "audio", "Audio"
        SUBTITLE = "subtitle", "Subtitle"
        TRANSCRIPT = "transcript", "Transcript"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    lesson = models.ForeignKey(
        "courses.CourseLesson",
        on_delete=models.CASCADE,
        related_name="media",
    )

    stored_file = models.ForeignKey(
        "storage.StoredFile",
        on_delete=models.PROTECT,
        related_name="lesson_media",
    )

    media_type = models.CharField(
        max_length=20,
        choices=MediaType.choices,
    )

    language = models.CharField(
        max_length=10,
        blank=True,
    )

    sort_order = models.PositiveIntegerField(default=0)

    is_primary = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_lesson_media"
        ordering = ["sort_order"]

        indexes = [
            models.Index(
                fields=["lesson", "media_type"],
                name="courses_lesson_media_type_idx",
            ),
        ]

        constraints = [
            models.UniqueConstraint(
                fields=["lesson", "media_type"],
                condition=models.Q(is_primary=True),
                name="courses_one_primary_lesson_media",
            ),
        ]

    def save(self, *args, **kwargs):
        version_status = self.lesson.section.version.status

        if version_status in {"published", "rejected"}:
            raise ValidationError(
                "Media of lessons in published or rejected versions is immutable."
            )

        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        version_status = self.lesson.section.version.status

        if version_status in {"published", "rejected"}:
            raise ValidationError(
                "Media of lessons in published or rejected versions cannot be deleted."
            )

        return super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.lesson.title} - {self.media_type}"