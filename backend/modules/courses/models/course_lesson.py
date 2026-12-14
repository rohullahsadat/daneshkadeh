import uuid

from django.core.exceptions import ValidationError
from django.db import models


class CourseLesson(models.Model):
    class LessonType(models.TextChoices):
        VIDEO = "video", "Video"
        AUDIO = "audio", "Audio"
        ARTICLE = "article", "Article"
        LIVE = "live", "Live Session"
        DOWNLOAD = "download", "Downloadable Resource"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    section = models.ForeignKey(
        "courses.CourseSection",
        on_delete=models.CASCADE,
        related_name="lessons",
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    lesson_type = models.CharField(
        max_length=20,
        choices=LessonType.choices,
        default=LessonType.VIDEO,
    )

    sort_order = models.PositiveIntegerField(default=0)
    duration_seconds = models.PositiveIntegerField(default=0)

    is_preview = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_course_lesson"
        ordering = ["sort_order"]

        indexes = [
            models.Index(
                fields=["section", "sort_order"],
                name="courses_lesson_order_idx",
            ),
            models.Index(
                fields=["lesson_type", "is_published"],
                name="courses_lesson_type_pub_idx",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.section.version.status in {"published", "rejected"}:
            raise ValidationError(
                "Lessons of published or rejected versions are immutable."
            )

        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.section.version.status in {"published", "rejected"}:
            raise ValidationError(
                "Lessons of published or rejected versions cannot be deleted."
            )

        return super().delete(*args, **kwargs)

    def __str__(self):
        return self.title