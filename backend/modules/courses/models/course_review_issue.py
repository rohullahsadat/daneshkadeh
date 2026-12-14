import uuid

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class CourseReviewIssue(models.Model):
    class Severity(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        RESOLVED = "resolved", "Resolved"
        ACCEPTED = "accepted", "Accepted"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    review = models.ForeignKey(
        "courses.CourseReview",
        on_delete=models.CASCADE,
        related_name="issues",
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    severity = models.CharField(
        max_length=10,
        choices=Severity.choices,
        default=Severity.MEDIUM,
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )

    resolution_note = models.TextField(blank=True)

    resolved_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_course_review_issue"
        ordering = ["sort_order", "created_at"]

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(status="open", resolved_at__isnull=True)
                    | (
                        Q(status__in=["resolved", "accepted"])
                        & Q(resolved_at__isnull=False)
                    )
                ),
                name="courses_issue_resolution_date_valid",
            ),
        ]

        indexes = [
            models.Index(
                fields=["review", "status"],
                name="courses_issue_rev_stat_idx",
            ),
        ]

    def clean(self):
        super().clean()

        if not self.title.strip():
            raise ValidationError({
                "title": "Issue title cannot be empty."
            })

        if not self.description.strip():
            raise ValidationError({
                "description": "Issue description cannot be empty."
            })

        if self.status in [
            self.Status.RESOLVED,
            self.Status.ACCEPTED,
        ]:
            if not self.resolution_note.strip():
                raise ValidationError({
                    "resolution_note": (
                        "A resolution note is required."
                    )
                })

    def save(self, *args, **kwargs):
        if self._state.adding:
            if self.review.status != "pending":
                raise ValidationError(
                    "Issues can only be created while "
                    "the review is pending."
                )

        else:
            previous = type(self).objects.get(pk=self.pk)

            immutable_fields = [
                "review_id",
                "title",
                "description",
                "severity",
                "created_at",
            ]

            for field in immutable_fields:
                if getattr(self, field) != getattr(previous, field):
                    raise ValidationError(
                        f"{field} cannot be changed after creation."
                    )

            if previous.status != self.Status.OPEN:
                raise ValidationError(
                    "A resolved or accepted issue cannot be changed."
                )

            if self.status != self.Status.OPEN:
                self.resolved_at = timezone.now()

        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Review issues cannot be deleted."
        )

    def __str__(self):
        return self.title