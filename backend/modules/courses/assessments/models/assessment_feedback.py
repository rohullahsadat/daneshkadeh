import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class AssessmentFeedback(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    assessment = models.ForeignKey(
        "courses.Assessment",
        on_delete=models.CASCADE,
        related_name="feedback_entries",
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assessment_feedback",
    )

    attempt = models.ForeignKey(
        "courses.AssessmentAttempt",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="feedback_entries",
    )

    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    comment = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_assessment_feedback"

        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(rating__isnull=True)
                    | models.Q(rating__gte=1, rating__lte=5)
                ),
                name="courses_assessment_feedback_rating_valid",
            ),
            models.UniqueConstraint(
                fields=["assessment", "student"],
                name="courses_assessment_feedback_unique",
            ),
        ]

        indexes = [
            models.Index(
                fields=["assessment", "-created_at"],
                name="courses_assess_feedback_idx",
            ),
        ]

    def clean(self):
        super().clean()

        if self.attempt_id:
            errors = {}

            if self.assessment_id != self.attempt.assessment_id:
                errors["attempt"] = (
                    "Attempt must belong to the selected assessment."
                )

            if self.student_id != self.attempt.student_id:
                errors["student"] = (
                    "Student must own the selected attempt."
                )

            if errors:
                raise ValidationError(errors)

    def __str__(self):
        return f"{self.assessment_id} - {self.student_id}"