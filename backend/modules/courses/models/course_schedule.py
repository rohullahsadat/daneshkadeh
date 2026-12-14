import uuid

from django.db import models


class CourseSchedule(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    course = models.OneToOneField(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="schedule",
    )

    enrollment_starts_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    enrollment_ends_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    starts_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    ends_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    scheduled_publication_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_course_schedule"
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(enrollment_ends_at__isnull=True)
                    | models.Q(enrollment_starts_at__isnull=True)
                    | models.Q(
                        enrollment_ends_at__gt=models.F(
                            "enrollment_starts_at"
                        )
                    )
                ),
                name="courses_schedule_enrollment_dates_valid",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(starts_at__isnull=True)
                    | models.Q(ends_at__isnull=True)
                    | models.Q(ends_at__gt=models.F("starts_at"))
                ),
                name="courses_schedule_course_dates_valid",
            ),
        ]

    def __str__(self):
        return f"Schedule: {self.course.code}"
