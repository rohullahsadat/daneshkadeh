import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
class CourseActivity(models.Model):
    class ActivityType(models.TextChoices):
        CREATED = "created", "Created"
        UPDATED = "updated", "Updated"
        COMMENTED = "commented", "Commented"
        REVIEW_SUBMITTED = "review_submitted", "Review Submitted"
        REVIEWED = "reviewed", "Reviewed"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="activities",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="course_activities",
    )
    activity_type = models.CharField(
        max_length=30,
        choices=ActivityType.choices,
        db_index=True,
    )
    description = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "courses_course_activity"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["course", "-created_at"],
                name="courses_activity_course_idx",
            ),
            models.Index(
                fields=["actor", "-created_at"],
                name="courses_activity_actor_idx",
            ),
        ]
    def clean(self):
        super().clean()
        if not isinstance(self.metadata, dict):
            raise ValidationError({
                "metadata": "Activity metadata must be a JSON object."
            })
    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError(
                "Course activity records cannot be modified."
            )
        self.full_clean()
        return super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Course activity records cannot be deleted."
        )
    def __str__(self):
        return f"{self.course.code} - {self.activity_type}"
