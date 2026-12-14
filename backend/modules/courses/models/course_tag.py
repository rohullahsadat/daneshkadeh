import uuid

from django.db import models


class CourseTag(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="course_tags",
    )

    tag = models.ForeignKey(
        "courses.Tag",
        on_delete=models.PROTECT,
        related_name="tag_courses",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "courses_course_tag"
        constraints = [
            models.UniqueConstraint(
                fields=["course", "tag"],
                name="courses_course_tag_unique",
            ),
        ]
        indexes = [
            models.Index(
                fields=["tag", "course"],
                name="courses_tag_course_idx",
            ),
        ]

    def __str__(self):
        return f"{self.course.code} - {self.tag.code}"
