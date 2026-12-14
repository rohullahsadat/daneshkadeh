import uuid

from django.db import models


class QuestionCategory(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="question_categories",
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
    )

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_question_category"
        ordering = ["sort_order", "name"]
        indexes = [
            models.Index(
                fields=["version", "sort_order"],
                name="courses_qcat_version_order_idx",
            ),
        ]

    def __str__(self):
        return self.name