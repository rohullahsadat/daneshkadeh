import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
class CourseReview(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        CHANGES_REQUESTED = "changes_requested", "Changes Requested"
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.PROTECT,
        related_name="reviews",
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="submitted_course_reviews",
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="managed_course_reviews",
        null=True,
        blank=True,
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    submission_note = models.TextField(blank=True)
    review_note = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )
    class Meta:
        db_table = "courses_course_review"
        ordering = ["-submitted_at"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(
                        status="pending",
                        reviewed_by__isnull=True,
                        reviewed_at__isnull=True,
                    )
                    | (
                        ~Q(status="pending")
                        & Q(reviewed_by__isnull=False)
                        & Q(reviewed_at__isnull=False)
                    )
                ),
                name="courses_review_status_data_valid",
            ),
        ]
        indexes = [
            models.Index(
                fields=["status", "submitted_at"],
                name="courses_review_status_date_idx",
            ),
            models.Index(
                fields=["course", "submitted_at"],
                name="courses_review_course_date_idx",
            ),
            models.Index(
                fields=["version", "status"],
                name="courses_review_ver_stat_idx",
            ),
        ]
    def clean(self):
        super().clean()
        if (
            self.course_id
            and self.version_id
            and self.version.course_id != self.course_id
        ):
            raise ValidationError({
                "version": (
                    "The selected version does not belong "
                    "to this course."
                )
            })
    def save(self, *args, **kwargs):
        if not self._state.adding:
            previous = type(self).objects.get(pk=self.pk)
            immutable_fields = (
                "course_id",
                "version_id",
                "submitted_by_id",
                "submission_note",
                "submitted_at",
            )
            for field in immutable_fields:
                if getattr(self, field) != getattr(previous, field):
                    raise ValidationError(
                        f"The field '{field}' cannot be changed."
                    )
            if previous.status != self.Status.PENDING:
                raise ValidationError(
                    "A completed course review cannot be modified."
                )
        self.full_clean()
        super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Course review records cannot be deleted."
        )
    def __str__(self):
        return (
            f"{self.course.code} "
            f"- v{self.version.version_number} "
            f"- {self.status}"
        )
