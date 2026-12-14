import uuid
from django.core.exceptions import ValidationError
from django.db import models
class CourseDuration(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    version = models.OneToOneField(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="duration",
    )
    estimated_duration_minutes = models.PositiveIntegerField(default=0)
    total_video_minutes = models.PositiveIntegerField(default=0)
    total_lecture_count = models.PositiveIntegerField(default=0)
    total_section_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "courses_course_duration"
    def _ensure_version_editable(self):
        if self.version.status in ("published", "rejected"):
            raise ValidationError(
                "Duration of a published or rejected version cannot be changed."
            )
    def save(self, *args, **kwargs):
        self._ensure_version_editable()
        self.full_clean()
        return super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        self._ensure_version_editable()
        return super().delete(*args, **kwargs)
    def __str__(self):
        return (
            f"Duration: {self.version.course.code} "
            f"- v{self.version.version_number}"
        )
