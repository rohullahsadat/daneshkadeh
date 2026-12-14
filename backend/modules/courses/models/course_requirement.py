import uuid
from django.core.exceptions import ValidationError
from django.db import models
class CourseRequirement(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="requirements",
    )
    required_course = models.ForeignKey(
        "courses.Course",
        on_delete=models.PROTECT,
        related_name="required_by_versions",
    )
    is_mandatory = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "courses_course_requirement"
        ordering = ["sort_order"]
        constraints = [
            models.UniqueConstraint(
                fields=["version", "required_course"],
                name="courses_version_requirement_unique",
            ),
        ]
        indexes = [
            models.Index(
                fields=["version", "sort_order"],
                name="courses_version_req_order_idx",
            ),
        ]
    def _ensure_version_editable(self):
        if self.version.status in {"published", "rejected"}:
            raise ValidationError(
                "Requirements of published or rejected versions are immutable."
            )
    def clean(self):
        super().clean()
        if (
            self.version_id
            and self.required_course_id
            and self.version.course_id == self.required_course_id
        ):
            raise ValidationError({
                "required_course": (
                    "A course cannot require itself."
                )
            })
    def save(self, *args, **kwargs):
        self._ensure_version_editable()
        self.full_clean()
        super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        self._ensure_version_editable()
        return super().delete(*args, **kwargs)
    def __str__(self):
        return (
            f"{self.version.course.code} "
            f"- v{self.version.version_number} "
            f"requires {self.required_course.code}"
        )
