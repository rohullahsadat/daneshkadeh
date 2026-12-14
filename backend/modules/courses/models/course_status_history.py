import uuid

from django.conf import settings
from django.db import models


class CourseStatusHistory(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.PROTECT,
        related_name="status_history",
    )

    previous_status = models.CharField(max_length=20)

    new_status = models.CharField(max_length=20)

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="course_status_changes",
    )

    reason = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_course_status_history"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["course", "-created_at"],
                name="courses_status_course_date_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.course.code}: "
            f"{self.previous_status} -> {self.new_status}"
        )
