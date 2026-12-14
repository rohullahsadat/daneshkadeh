import uuid

from django.core.exceptions import ValidationError
from django.db import models


class AssessmentAttemptQuestion(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    attempt = models.ForeignKey(
        "courses.AssessmentAttempt",
        on_delete=models.CASCADE,
        related_name="attempt_questions",
    )

    question = models.ForeignKey(
        "courses.Question",
        on_delete=models.PROTECT,
        related_name="attempt_questions",
    )

    points = models.DecimalField(
        max_digits=8,
        decimal_places=2,
    )

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_assessment_attempt_question"
        ordering = ["sort_order"]

        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"],
                name="courses_attempt_question_unique",
            ),
            models.CheckConstraint(
                condition=models.Q(points__gt=0),
                name="courses_attempt_question_points_valid",
            ),
        ]

        indexes = [
            models.Index(
                fields=["attempt", "sort_order"],
                name="courses_attempt_q_order_idx",
            ),
        ]

    def clean(self):
        super().clean()
        errors = {}

        if self.attempt_id and self.question_id:
            if (
                self.attempt.assessment.version_id
                != self.question.version_id
            ):
                errors["question"] = (
                    "Question must belong to the same course version "
                    "as the assessment."
                )

            if not self.attempt.assessment.assessment_questions.filter(
                question_id=self.question_id
            ).exists():
                errors["question"] = (
                    "Question must be assigned to the assessment."
                )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.attempt_id} - {self.question_id}"
