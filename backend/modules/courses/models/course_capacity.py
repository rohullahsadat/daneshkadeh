import uuid
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
class CourseCapacity(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    course = models.OneToOneField(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="capacity",
    )
    is_limited = models.BooleanField(default=False)
    maximum_students = models.PositiveIntegerField(
        null=True,
        blank=True,
    )
    waitlist_enabled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "courses_course_capacity"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(is_limited=True, maximum_students__gt=0)
                    | (
                        Q(is_limited=False)
                        & Q(maximum_students__isnull=True)
                    )
                ),
                name="courses_capacity_limit_valid",
            ),
            models.CheckConstraint(
                condition=(
                    Q(waitlist_enabled=False)
                    | Q(is_limited=True)
                ),
                name="courses_capacity_waitlist_requires_limit",
            ),
        ]
    def clean(self):
        super().clean()
        if self.is_limited and self.maximum_students is None:
            raise ValidationError({
                "maximum_students": (
                    "Maximum students is required for limited-capacity courses."
                )
            })
        if not self.is_limited and self.maximum_students is not None:
            raise ValidationError({
                "maximum_students": (
                    "Maximum students must be empty for unlimited courses."
                )
            })
        if self.waitlist_enabled and not self.is_limited:
            raise ValidationError({
                "waitlist_enabled": (
                    "Waitlist can only be enabled for limited-capacity courses."
                )
            })
    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
    def __str__(self):
        return f"Capacity: {self.course.code}"
