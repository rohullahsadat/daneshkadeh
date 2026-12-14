import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class CourseReviewResponse(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    issue = models.ForeignKey(
        "courses.CourseReviewIssue",
        on_delete=models.CASCADE,
        related_name="responses",
    )

    responded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="course_review_responses",
    )

    response = models.TextField(blank=True)

    attachment = models.ForeignKey(
        "storage.StoredFile",
        on_delete=models.PROTECT,
        related_name="course_review_responses",
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_course_review_response"
        ordering = ["created_at"]

        constraints = [
            models.CheckConstraint(
                condition=(
                    ~Q(response="")
                    | Q(attachment__isnull=False)
                ),
                name="courses_response_content_required",
            ),
        ]

        indexes = [
            models.Index(
                fields=["issue", "created_at"],
                name="courses_resp_issue_date_idx",
            ),
        ]

    def clean(self):
        super().clean()

        if not (self.response or "").strip() and not self.attachment_id:
            raise ValidationError(
                "A response must contain text or an attachment."
            )

        if self.issue_id and self.issue.status != "open":
            raise ValidationError(
                "Responses cannot be added to a closed issue."
            )

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError(
                "Review responses cannot be modified."
            )

        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Review responses cannot be deleted."
        )

    def __str__(self):
        return f"Response to: {self.issue.title}"