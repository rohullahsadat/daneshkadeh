import uuid

from django.core.exceptions import ValidationError
from django.db import models


class StudentAnswer(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    attempt_question = models.OneToOneField(
        "courses.AssessmentAttemptQuestion",
        on_delete=models.CASCADE,
        related_name="answer",
    )

    selected_options = models.ManyToManyField(
        "courses.QuestionOption",
        blank=True,
        related_name="student_answers",
    )

    text_answer = models.TextField(blank=True)

    awarded_points = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        null=True,
        blank=True,
    )

    is_correct = models.BooleanField(null=True, blank=True)

    feedback = models.TextField(blank=True)

    answered_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_student_answer"

        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(awarded_points__isnull=True)
                    | models.Q(awarded_points__gte=0)
                ),
                name="courses_answer_points_valid",
            ),
        ]

    def clean(self):
        super().clean()

        if (
            self.attempt_question_id
            and self.awarded_points is not None
            and self.awarded_points
            > self.attempt_question.points
        ):
            raise ValidationError({
                "awarded_points": (
                    "Awarded points cannot exceed the question points."
                )
            })

    def __str__(self):
        return (
            f"{self.attempt_question.attempt_id} - "
            f"{self.attempt_question.question_id}"
        )