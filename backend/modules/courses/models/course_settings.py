
import uuid

from django.db import models
from django.db.models import Q


class CourseSettings(models.Model):
    class AccessType(models.TextChoices):
        LIFETIME = "lifetime", "Lifetime"
        LIMITED = "limited", "Limited Duration"
        SCHEDULED = "scheduled", "Scheduled"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    version = models.OneToOneField(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="settings",
    )

    access_type = models.CharField(
        max_length=20,
        choices=AccessType.choices,
        default=AccessType.LIFETIME,
    )

    access_duration_days = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    allow_self_paced = models.BooleanField(default=True)

    allow_downloads = models.BooleanField(default=False)

    allow_mobile_access = models.BooleanField(default=True)

    allow_certificate = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_course_settings"

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(
                        access_type="limited",
                        access_duration_days__isnull=False,
                        access_duration_days__gt=0,
                    )
                    | (
                        ~Q(access_type="limited")
                        & Q(access_duration_days__isnull=True)
                    )
                ),
                name="courses_settings_access_duration_valid",
            ),
        ]

    def __str__(self):
        return (
            f"Settings: {self.version.course.code} "
            f"- v{self.version.version_number}"
        )
