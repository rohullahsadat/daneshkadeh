import uuid

from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError


class CourseInternalNote(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="internal_notes",
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="course_internal_notes",
    )

    note = models.TextField()

    is_important = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_course_internal_note"
        ordering = ["-is_important", "-created_at"]
        indexes = [
            models.Index(
                fields=["course", "-created_at"],
                name="courses_note_course_date_idx",
            ),
        ]
    def clean(self):
     super().clean()

     if not self.note or not self.note.strip():
        raise ValidationError({
            "note": "Internal note cannot be empty."
        })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    def __str__(self):
        return f"Internal note: {self.course.code}"
