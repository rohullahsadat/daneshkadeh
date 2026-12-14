import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class AssessmentAttempt(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "In Progress"
        SUBMITTED = "submitted", "Submitted"
        GRADED = "graded", "Graded"
        EXPIRED = "expired", "Expired"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    assessment = models.ForeignKey(
        "courses.Assessment",
        on_delete=models.PROTECT,
        related_name="attempts",
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assessment_attempts",
    )

    attempt_number = models.PositiveSmallIntegerField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IN_PROGRESS,
    )

    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    graded_at = models.DateTimeField(null=True, blank=True)

    score = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        null=True,
        blank=True,
    )

    is_passed = models.BooleanField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_assessment_attempt"
        ordering = ["-started_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["assessment", "student", "attempt_number"],
                name="courses_unique_assessment_attempt",
            ),
            models.CheckConstraint(
                condition=Q(attempt_number__gte=1),
                name="courses_attempt_number_valid",
            ),
            models.CheckConstraint(
                condition=Q(score__isnull=True) | Q(score__gte=0),
                name="courses_attempt_score_valid",
            ),
            models.CheckConstraint(
                condition=(
                    Q(
                        status="in_progress",
                        submitted_at__isnull=True,
                        graded_at__isnull=True,
                        score__isnull=True,
                        is_passed__isnull=True,
                    )
                    | Q(
                        status="submitted",
                        submitted_at__isnull=False,
                        graded_at__isnull=True,
                        score__isnull=True,
                        is_passed__isnull=True,
                    )
                    | Q(
                        status="graded",
                        submitted_at__isnull=False,
                        graded_at__isnull=False,
                        score__isnull=False,
                        is_passed__isnull=False,
                    )
                    | Q(
                        status="expired",
                        submitted_at__isnull=True,
                        graded_at__isnull=True,
                        score__isnull=True,
                        is_passed__isnull=True,
                    )
                ),
                name="courses_attempt_status_consistency",
            ),
        ]

        indexes = [
            models.Index(
                fields=["student", "assessment", "-started_at"],
                name="courses_attempt_student_idx",
            ),
            models.Index(
                fields=["assessment", "status"],
                name="courses_attempt_status_idx",
            ),
        ]

    def clean(self):
        super().clean()
        errors = {}

        if self.submitted_at and self.submitted_at < self.started_at:
            errors["submitted_at"] = (
                "Submission time cannot be before the attempt start."
            )

        if (
            self.graded_at
            and self.submitted_at
            and self.graded_at < self.submitted_at
        ):
            errors["graded_at"] = (
                "Grading time cannot be before submission."
            )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.student_id} - {self.assessment.title}"