import uuid

from django.db import models


class QuestionOption(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    question = models.ForeignKey(
        "courses.Question",
        on_delete=models.CASCADE,
        related_name="options",
    )

    text = models.TextField()

    is_correct = models.BooleanField(default=False)

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_question_option"
        ordering = ["sort_order"]

        indexes = [
            models.Index(
                fields=["question", "sort_order"],
                name="courses_question_option_idx",
            ),
        ]

    def __str__(self):
        return self.text[:100]