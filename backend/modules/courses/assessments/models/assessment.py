import uuid

from django.core.exceptions import ValidationError
from django.db import models


class Assessment(models.Model):
    class AssessmentType(models.TextChoices):
        QUIZ = "quiz", "Quiz"
        EXAM = "exam", "Exam"
        PRACTICE = "practice", "Practice"
        FINAL = "final", "Final Assessment"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="assessments",
    )

    section = models.ForeignKey(
        "courses.CourseSection",
        on_delete=models.CASCADE,
        related_name="assessments",
        null=True,
        blank=True,
    )

    lesson = models.ForeignKey(
        "courses.CourseLesson",
        on_delete=models.CASCADE,
        related_name="assessments",
        null=True,
        blank=True,
    )

    title = models.CharField(max_length=250)
    description = models.TextField(blank=True)

    assessment_type = models.CharField(
        max_length=20,
        choices=AssessmentType.choices,
        default=AssessmentType.QUIZ,
    )

    time_limit_minutes = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    passing_score = models.PositiveSmallIntegerField(default=60)

    max_attempts = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    shuffle_questions = models.BooleanField(default=False)
    show_correct_answers = models.BooleanField(default=True)
    is_published = models.BooleanField(default=False)

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_assessment"
        ordering = ["sort_order"]

        indexes = [
            models.Index(
                fields=["version", "is_published"],
                name="courses_assessment_pub_idx",
            ),
        ]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(passing_score__lte=100),
                name="courses_assessment_pass_valid",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(time_limit_minutes__isnull=True)
                    | models.Q(time_limit_minutes__gt=0)
                ),
                name="courses_assessment_time_valid",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(max_attempts__isnull=True)
                    | models.Q(max_attempts__gt=0)
                ),
                name="courses_assessment_attempts_valid",
            ),
        ]

    def clean(self):
        super().clean()
        errors = {}

        if self.section_id and self.version_id:
            if self.section.version_id != self.version_id:
                errors["section"] = (
                    "Section must belong to the selected course version."
                )

        if self.lesson_id and self.version_id:
            if self.lesson.section.version_id != self.version_id:
                errors["lesson"] = (
                    "Lesson must belong to the selected course version."
                )

        if self.section_id and self.lesson_id:
            if self.lesson.section_id != self.section_id:
                errors["lesson"] = (
                    "Lesson must belong to the selected section."
                )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.title