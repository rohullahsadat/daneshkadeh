import uuid

from django.db import models


class QuestionTranslation(models.Model):
    class Language(models.TextChoices):
        FA = "fa", "Persian"
        PS = "ps", "Pashto"
        EN = "en", "English"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    question = models.ForeignKey(
        "courses.Question",
        on_delete=models.CASCADE,
        related_name="translations",
    )

    language = models.CharField(
        max_length=2,
        choices=Language.choices,
    )

    text = models.TextField()
    explanation = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_question_translation"
        constraints = [
            models.UniqueConstraint(
                fields=["question", "language"],
                name="courses_question_translation_unique",
            ),
        ]
        ordering = ["language"]

    def __str__(self):
        return f"{self.question_id} - {self.language}"