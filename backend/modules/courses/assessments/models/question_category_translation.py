import uuid

from django.db import models


class QuestionCategoryTranslation(models.Model):
    class Language(models.TextChoices):
        FA = "fa", "Persian"
        PS = "ps", "Pashto"
        EN = "en", "English"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    category = models.ForeignKey(
        "courses.QuestionCategory",
        on_delete=models.CASCADE,
        related_name="translations",
    )

    language = models.CharField(
        max_length=2,
        choices=Language.choices,
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_question_category_translation"
        constraints = [
            models.UniqueConstraint(
                fields=["category", "language"],
                name="courses_qcat_translation_unique",
            ),
        ]
        ordering = ["language"]

    def __str__(self):
        return f"{self.category_id} - {self.language}"