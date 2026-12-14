
import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class Course(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        IN_REVIEW = "in_review", "In Review"
        APPROVED = "approved", "Approved"
        PUBLISHED = "published", "Published"
        REJECTED = "rejected", "Rejected"
        ARCHIVED = "archived", "Archived"

    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"
        ALL_LEVELS = "all_levels", "All Levels"

    class Language(models.TextChoices):
        FARSI = "fa", "Persian"
        PASHTO = "ps", "Pashto"
        ENGLISH = "en", "English"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_courses",
        null=True,
        blank=True,
    )

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.PROTECT,
        related_name="courses",
        null=True,
        blank=True,
    )

    category = models.ForeignKey(
        "courses.Category",
        on_delete=models.PROTECT,
        related_name="courses",
    )

    code = models.SlugField(
        max_length=120,
        unique=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )

    level = models.CharField(
        max_length=20,
        choices=Level.choices,
        default=Level.ALL_LEVELS,
    )

    language = models.CharField(
        max_length=2,
        choices=Language.choices,
        default=Language.FARSI,
    )

    current_published_version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.PROTECT,
        related_name="currently_published_for_courses",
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
        db_table = "courses_course"
        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(owner__isnull=False, organization__isnull=True)
                    | Q(owner__isnull=True, organization__isnull=False)
                ),
                name="courses_exactly_one_owner",
            ),
        ]

        indexes = [
            models.Index(
                fields=["status", "created_at"],
                name="courses_status_created_idx",
            ),
            models.Index(
                fields=["category", "status"],
                name="courses_category_status_idx",
            ),
            models.Index(
                fields=["owner", "status"],
                name="courses_owner_status_idx",
            ),
            models.Index(
                fields=["organization", "status"],
                name="courses_org_status_idx",
            ),
        ]

    def __str__(self):
        return self.code
