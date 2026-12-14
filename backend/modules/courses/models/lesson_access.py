import uuid
from django.core.exceptions import ValidationError
from django.db import models
class LessonAccess(models.Model):
    class AccessType(models.TextChoices):
        ENROLLED = "enrolled", "Enrolled Students"
        FREE = "free", "Free Access"
        PREVIEW = "preview", "Preview"
        LOCKED = "locked", "Locked"
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    lesson = models.OneToOneField(
        "courses.CourseLesson",
        on_delete=models.CASCADE,
        related_name="access_settings",
    )
    access_type = models.CharField(
        max_length=20,
        choices=AccessType.choices,
        default=AccessType.ENROLLED,
    )
    available_from = models.DateTimeField(
        null=True,
        blank=True,
    )
    available_until = models.DateTimeField(
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "courses_lesson_access"
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(available_until__isnull=True)
                    | models.Q(available_from__isnull=True)
                    | models.Q(available_until__gt=models.F("available_from"))
                ),
                name="courses_valid_lesson_access_dates",
            ),
        ]
    def _ensure_version_editable(self):
        status = self.lesson.section.version.status
        if status in ("published", "rejected"):
            raise ValidationError(
                "Access settings of published or rejected versions cannot be changed."
            )
    def save(self, *args, **kwargs):
        self._ensure_version_editable()
        self.full_clean()
        return super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        self._ensure_version_editable()
        return super().delete(*args, **kwargs)
    def __str__(self):
        return f"Access: {self.lesson.title}"
