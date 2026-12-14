import uuid

from django.db import models


class AssessmentQuestionPool(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    assessment = models.ForeignKey(
        "courses.Assessment",
        on_delete=models.CASCADE,
        related_name="question_pools",
    )

    bank = models.ForeignKey(
        "courses.QuestionBank",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="assessment_pools",
    )

    category = models.ForeignKey(
        "courses.QuestionCategory",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="assessment_pools",
    )

    question_count = models.PositiveIntegerField()
    points_per_question = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=1,
    )

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_assessment_question_pool"
        ordering = ["sort_order"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(bank__isnull=False, category__isnull=True)
                    | models.Q(bank__isnull=True, category__isnull=False)
                ),
                name="courses_assessment_pool_one_source",
            ),
            models.CheckConstraint(
                condition=models.Q(question_count__gt=0),
                name="courses_assessment_pool_count_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(points_per_question__gt=0),
                name="courses_assessment_pool_points_positive",
            ),
        ]
        indexes = [
            models.Index(
                fields=["assessment", "sort_order"],
                name="courses_assess_pool_order_idx",
            ),
        ]

    def __str__(self):
        return f"{self.assessment_id} - {self.question_count}"