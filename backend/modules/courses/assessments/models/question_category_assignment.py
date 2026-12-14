import uuid

from django.db import models


class QuestionCategoryAssignment(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    question = models.ForeignKey(
        "courses.Question",
        on_delete=models.CASCADE,
        related_name="category_assignments",
    )

    category = models.ForeignKey(
        "courses.QuestionCategory",
        on_delete=models.CASCADE,
        related_name="question_assignments",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_question_category_assignment"
        constraints = [
            models.UniqueConstraint(
                fields=["question", "category"],
                name="courses_qcat_assignment_unique",
            ),
        ]
        indexes = [
            models.Index(
                fields=["category", "question"],
                name="courses_qcat_assignment_idx",
            ),
        ]

    def __str__(self):
        return f"{self.question_id} - {self.category_id}"