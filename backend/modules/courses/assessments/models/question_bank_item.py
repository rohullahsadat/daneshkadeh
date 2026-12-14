import uuid

from django.db import models


class QuestionBankItem(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    bank = models.ForeignKey(
        "courses.QuestionBank",
        on_delete=models.CASCADE,
        related_name="items",
    )

    question = models.ForeignKey(
        "courses.Question",
        on_delete=models.CASCADE,
        related_name="bank_items",
    )

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_question_bank_item"
        ordering = ["sort_order"]
        constraints = [
            models.UniqueConstraint(
                fields=["bank", "question"],
                name="courses_qbank_item_unique",
            ),
        ]
        indexes = [
            models.Index(
                fields=["bank", "sort_order"],
                name="courses_qbank_item_order_idx",
            ),
        ]

    def __str__(self):
        return f"{self.bank_id} - {self.question_id}"