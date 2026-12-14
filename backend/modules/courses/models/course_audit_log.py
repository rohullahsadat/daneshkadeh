import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
class CourseAuditLog(models.Model):
    class Action(models.TextChoices):
        CREATED = "created", "Created"
        UPDATED = "updated", "Updated"
        SUBMITTED = "submitted", "Submitted for Review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"
        DELETED = "deleted", "Deleted"
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.PROTECT,
        related_name="audit_logs",
    )
    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.PROTECT,
        related_name="audit_logs",
        null=True,
        blank=True,
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="course_audit_logs",
    )
    action = models.CharField(
        max_length=20,
        choices=Action.choices,
    )
    changes = models.JSONField(default=dict, blank=True)
    description = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "courses_course_audit_log"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["course", "-created_at"],
                name="courses_audit_course_date_idx",
            ),
            models.Index(
                fields=["version", "-created_at"],
                name="courses_audit_version_date_idx",
            ),
            models.Index(
                fields=["actor", "-created_at"],
                name="courses_audit_actor_date_idx",
            ),
            models.Index(
                fields=["action", "-created_at"],
                name="courses_audit_action_date_idx",
            ),
        ]
    def clean(self):
        super().clean()
        if not isinstance(self.changes, dict):
            raise ValidationError({
                "changes": "Audit changes must be a JSON object."
            })
        if (
            self.version_id
            and self.course_id
            and self.version.course_id != self.course_id
        ):
            raise ValidationError({
                "version": "The selected version does not belong to this course."
            })
    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError(
                "Audit log records cannot be modified."
            )
        self.full_clean()
        return super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Audit log records cannot be deleted."
        )
    def __str__(self):
        return f"{self.course.code} - {self.action}"
