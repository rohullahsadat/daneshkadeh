import uuid

from django.conf import settings
from django.db import models


class QuestionBank(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="question_banks",
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_question_banks",
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_question_bank"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["version", "name"],
                name="courses_question_bank_name_unique",
            ),
        ]
        indexes = [
            models.Index(
                fields=["version", "is_active"],
                name="courses_qbank_ver_active_idx",
            ),
        ]

    def __str__(self):
        return self.name
