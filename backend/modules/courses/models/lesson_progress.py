import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
class LessonProgress(models.Model):
    class Status(models.TextChoices):
        NOT_STARTED = "not_started", "Not Started"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    lesson = models.ForeignKey(
        "courses.CourseLesson",
        on_delete=models.CASCADE,
        related_name="student_progress",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lesson_progress",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NOT_STARTED,
    )
    progress_percent = models.PositiveSmallIntegerField(default=0)
    last_position_seconds = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "courses_lesson_progress"
        constraints = [
            models.UniqueConstraint(
                fields=["lesson", "student"],
                name="courses_unique_lesson_student_progress",
            ),
            models.CheckConstraint(
                condition=Q(progress_percent__lte=100),
                name="courses_lesson_progress_percent_valid",
            ),
        ]
        indexes = [
            models.Index(
                fields=["student", "status"],
                name="courses_lesson_progress_idx",
            ),
        ]
    def clean(self):
        super().clean()
        if self.status == self.Status.COMPLETED:
            if self.progress_percent != 100:
                raise ValidationError({
                    "progress_percent": (
                        "Completed lessons must have 100% progress."
                    )
                })
            if self.completed_at is None:
                raise ValidationError({
                    "completed_at": (
                        "Completed lessons must have a completion date."
                    )
                })
        elif self.progress_percent == 100:
            raise ValidationError({
                "status": (
                    "Lessons with 100% progress must be completed."
                )
            })
        elif self.completed_at is not None:
            raise ValidationError({
                "completed_at": (
                    "Only completed lessons can have a completion date."
                )
            })
        if (
            self.started_at
            and self.completed_at
            and self.completed_at < self.started_at
        ):
            raise ValidationError({
                "completed_at": (
                    "Completion date cannot be before the start date."
                )
            })
    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
    def __str__(self):
        return f"{self.student_id} - {self.lesson.title}"
