import uuid
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
class CourseDisplay(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    course = models.OneToOneField(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="display_settings",
    )
    is_featured = models.BooleanField(default=False)
    is_visible = models.BooleanField(default=True)
    show_on_homepage = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    homepage_priority = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "courses_course_display"
        ordering = ["sort_order"]
        indexes = [
            models.Index(
                fields=["is_visible", "sort_order"],
                name="courses_display_order_idx",
            ),
            models.Index(
                fields=["show_on_homepage", "homepage_priority"],
                name="courses_home_priority_idx",
            ),
            models.Index(
                fields=["is_featured", "is_visible"],
                name="courses_featured_idx",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(is_visible=True)
                    | Q(is_featured=False, show_on_homepage=False)
                ),
                name="courses_hidden_display_not_promoted",
            ),
        ]
    def clean(self):
        super().clean()
        if not self.is_visible and (
            self.is_featured or self.show_on_homepage
        ):
            raise ValidationError(
                "A hidden course cannot be featured or shown on homepage."
            )
    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
    def __str__(self):
        return f"Display: {self.course.code}"
