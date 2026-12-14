import uuid
from django.db import models
class Skill(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    code = models.SlugField(
        max_length=100,
        unique=True,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "courses_skill"
        ordering = ["code"]
        verbose_name = "Course Skill"
        verbose_name_plural = "Course Skills"
    def __str__(self):
        return self.code
