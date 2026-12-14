
import uuid

from django.core.exceptions import ValidationError
from django.db import models


class CourseSection(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="sections",
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_course_section"
        ordering = ["sort_order"]

        indexes = [
            models.Index(
                fields=["version", "sort_order"],
                name="courses_section_order_idx",
            ),
        ]

    def __str__(self):
        return f"{self.title} - {self.version}"

    def save(self, *args, **kwargs):
        if self.version.status in {
            "published",
            "rejected",
        }:
            raise ValidationError(
                "Sections of published or rejected versions are immutable."
            )

        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.version.status in {
            "published",
            "rejected",
        }:
            raise ValidationError(
                "Sections of published or rejected versions cannot be deleted."
            )

        return super().delete(*args, **kwargs)
