import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class AssessmentAttemptHistory(models.Model):
    class Action(models.TextChoices):
        STARTED = "started", "Started"
        ANSWERED = "answered", "Answered"
        SUBMITTED = "submitted", "Submitted"
        GRADED = "graded", "Graded"
        EXPIRED = "expired", "Expired"
        REOPENED = "reopened", "Reopened"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    attempt = models.ForeignKey(
        "courses.AssessmentAttempt",
        on_delete=models.CASCADE,
        related_name="history",
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="assessment_attempt_history",
    )

    action = models.CharField(
        max_length=20,
        choices=Action.choices,
    )

    description = models.TextField(blank=True)

    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_assessment_attempt_history"
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["attempt", "-created_at"],
                name="courses_attempt_history_idx",
            ),
            models.Index(
                fields=["action", "-created_at"],
                name="courses_attempt_action_idx",
            ),
        ]

    def clean(self):
        super().clean()

        if not isinstance(self.metadata, dict):
            raise ValidationError({
                "metadata": "Metadata must be a JSON object."
            })

    def __str__(self):
        return f"{self.attempt_id} - {self.action}"