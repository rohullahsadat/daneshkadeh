
import uuid

from django.db import models
from django.db.models import Q


class CourseSkill(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="course_skills",
    )

    skill = models.ForeignKey(
        "courses.Skill",
        on_delete=models.PROTECT,
        related_name="skill_course_versions",
    )

    sort_order = models.PositiveIntegerField(default=0)

    is_primary = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_course_skill"
        ordering = ["sort_order"]

        constraints = [
            models.UniqueConstraint(
                fields=["version", "skill"],
                name="courses_version_skill_unique",
            ),
            models.UniqueConstraint(
                fields=["version"],
                condition=Q(is_primary=True),
                name="courses_version_primary_skill_unique",
            ),
        ]

        indexes = [
            models.Index(
                fields=["version", "sort_order"],
                name="courses_ver_skill_ord_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.version.course.code} "
            f"- v{self.version.version_number} "
            f"- {self.skill.code}"
        )

