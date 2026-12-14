import uuid

from django.db import models


class QuestionOptionTranslation(models.Model):
    class Language(models.TextChoices):
        FA = "fa", "Persian"
        PS = "ps", "Pashto"
        EN = "en", "English"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    option = models.ForeignKey(
        "courses.QuestionOption",
        on_delete=models.CASCADE,
        related_name="translations",
    )

    language = models.CharField(
        max_length=2,
        choices=Language.choices,
    )

    text = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_question_option_translation"
        constraints = [
            models.UniqueConstraint(
                fields=["option", "language"],
                name="courses_question_option_translation_unique",
            ),
        ]
        ordering = ["language"]

    def __str__(self):
        return f"{self.option_id} - {self.language}"