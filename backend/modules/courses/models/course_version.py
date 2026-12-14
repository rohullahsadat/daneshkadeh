
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class CourseVersion(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        IN_REVIEW = "in_review", "In Review"
        APPROVED = "approved", "Approved"
        PUBLISHED = "published", "Published"
        REJECTED = "rejected", "Rejected"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="versions",
    )

    version_number = models.PositiveIntegerField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )

    change_summary = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_course_versions",
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reviewed_course_versions",
        null=True,
        blank=True,
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    published_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_course_version"
        ordering = ["-version_number"]

        constraints = [
            models.UniqueConstraint(
                fields=["course", "version_number"],
                name="courses_course_version_unique",
            ),
            models.CheckConstraint(
                condition=Q(version_number__gt=0),
                name="courses_version_number_positive",
            ),
            models.CheckConstraint(
                condition=(
                    Q(
                        status="published",
                        published_at__isnull=False,
                    )
                    | (
                        ~Q(status="published")
                        & Q(published_at__isnull=True)
                    )
                ),
                name="courses_version_publish_date_valid",
            ),
            models.CheckConstraint(
                condition=(
                    Q(
                        reviewed_by__isnull=True,
                        reviewed_at__isnull=True,
                    )
                    | Q(
                        reviewed_by__isnull=False,
                        reviewed_at__isnull=False,
                    )
                ),
                name="courses_version_review_data_valid",
            ),
        ]

        indexes = [
            models.Index(
                fields=["course", "status"],
                name="courses_version_status_idx",
            ),
        ]

    def __str__(self):
        return f"{self.course.code} - v{self.version_number}"

    def save(self, *args, **kwargs):
        if self._state.adding:
            if self.status != self.Status.DRAFT:
                raise ValidationError(
                    "A new course version must start as a draft."
                )
        else:
            previous = (
                type(self).objects
                .only("status")
                .get(pk=self.pk)
            )

            allowed_transitions = {
                self.Status.DRAFT: {
                    self.Status.DRAFT,
                    self.Status.IN_REVIEW,
                },
                self.Status.IN_REVIEW: {
                    self.Status.IN_REVIEW,
                    self.Status.DRAFT,
                    self.Status.APPROVED,
                    self.Status.REJECTED,
                },
                self.Status.APPROVED: {
                    self.Status.APPROVED,
                    self.Status.DRAFT,
                    self.Status.PUBLISHED,
                },
                self.Status.PUBLISHED: set(),
                self.Status.REJECTED: set(),
            }

            if previous.status in {
                self.Status.PUBLISHED,
                self.Status.REJECTED,
            }:
                raise ValidationError(
                    "Published or rejected versions are immutable."
                )

            if self.status not in allowed_transitions[previous.status]:
                raise ValidationError(
                    f"Invalid version status transition: "
                    f"{previous.status} -> {self.status}."
                )

            if previous.status != self.Status.DRAFT:
                protected_fields = [
                    "course_id",
                    "version_number",
                    "change_summary",
                    "created_by_id",
                ]

                for field in protected_fields:
                    if getattr(self, field) != getattr(
                        type(self).objects.only(field).get(pk=self.pk),
                        field,
                    ):
                        raise ValidationError(
                            "Version content cannot be modified "
                            "after submission for review."
                        )

        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.status != self.Status.DRAFT:
            raise ValidationError(
                "Only draft versions can be deleted."
            )

        return super().delete(*args, **kwargs)
