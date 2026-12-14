
import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class CourseInstructor(models.Model):
    class Role(models.TextChoices):
        LEAD = "lead", "Lead Instructor"
        CO_INSTRUCTOR = "co_instructor", "Co-Instructor"

    class Status(models.TextChoices):
        INVITED = "invited", "Invited"
        ACTIVE = "active", "Active"
        REJECTED = "rejected", "Rejected"
        ENDED = "ended", "Ended"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="instructor_assignments",
    )

    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="course_instructor_assignments",
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CO_INSTRUCTOR,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.INVITED,
        db_index=True,
    )

    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sent_course_invitations",
    )

    accepted_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    ended_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_course_instructor"
        ordering = ["created_at"]

        constraints = [
    models.UniqueConstraint(
        fields=["course", "instructor"],
        condition=Q(status__in=["invited", "active"]),
        name="courses_unique_active_instructor",
    ),
    models.UniqueConstraint(
        fields=["course"],
        condition=Q(role="lead", status="active"),
        name="courses_one_active_lead",
    ),
    models.CheckConstraint(
        condition=(
            Q(status__in=["active", "ended"], accepted_at__isnull=False)
            | Q(status__in=["invited", "rejected"], accepted_at__isnull=True)
        ),
        name="courses_instructor_accepted_at_valid",
    ),
   models.CheckConstraint(
    condition=(
        Q(status="ended", ended_at__isnull=False)
        | (~Q(status="ended") & Q(ended_at__isnull=True))
    ),
    name="courses_instructor_ended_at_valid",
),
]
        indexes = [
            models.Index(
                fields=["course", "status"],
                name="courses_instructor_status_idx",
            ),
            models.Index(
                fields=["instructor", "status"],
                name="courses_user_instructor_idx",
            ),
        ]

    def __str__(self):
        return f"{self.instructor_id} - {self.course.code} ({self.role})"
