import uuid

from django.core.exceptions import ValidationError
from django.db import models


class AssessmentQuestion(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    assessment = models.ForeignKey(
        "courses.Assessment",
        on_delete=models.CASCADE,
        related_name="assessment_questions",
    )

    question = models.ForeignKey(
        "courses.Question",
        on_delete=models.PROTECT,
        related_name="assessment_usages",
    )

    points = models.PositiveSmallIntegerField(default=1)

    sort_order = models.PositiveIntegerField(default=0)

    is_required = models.BooleanField(default=True)

    class Meta:
        db_table = "courses_assessment_question"
        ordering = ["sort_order"]

        constraints = [
            models.UniqueConstraint(
                fields=["assessment", "question"],
                name="courses_unique_assessment_question",
            ),
            models.CheckConstraint(
                condition=models.Q(points__gt=0),
                name="courses_assessment_question_points_valid",
            ),
        ]

        indexes = [
            models.Index(
                fields=["assessment", "sort_order"],
                name="courses_assess_q_idx",
            ),
        ]

    def clean(self):
        super().clean()

        if (
            self.assessment_id
            and self.question_id
            and self.assessment.version_id != self.question.version_id
        ):
            raise ValidationError({
                "question": (
                    "Question and assessment must belong to the same course version."
                )
            })

    def __str__(self):
        return f"{self.assessment.title} - {self.question_id}"
