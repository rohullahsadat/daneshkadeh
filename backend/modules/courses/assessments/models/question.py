import uuid

from django.db import models


class Question(models.Model):
    class QuestionType(models.TextChoices):
        SINGLE_CHOICE = "single_choice", "Single Choice"
        MULTIPLE_CHOICE = "multiple_choice", "Multiple Choice"
        TRUE_FALSE = "true_false", "True / False"
        SHORT_ANSWER = "short_answer", "Short Answer"
        ESSAY = "essay", "Essay"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="questions",
    )

    question_type = models.CharField(
        max_length=30,
        choices=QuestionType.choices,
    )

    text = models.TextField()
    explanation = models.TextField(blank=True)

    default_points = models.PositiveSmallIntegerField(default=1)

    difficulty = models.PositiveSmallIntegerField(default=1)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_question"
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["version", "question_type", "is_active"],
                name="courses_question_bank_idx",
            ),
        ]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(difficulty__gte=1, difficulty__lte=5),
                name="courses_question_difficulty_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(default_points__gt=0),
                name="courses_question_points_valid",
            ),
        ]

    def __str__(self):
        return self.text[:100]