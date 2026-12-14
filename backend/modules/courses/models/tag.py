import uuid
from django.db import models
class Tag(models.Model):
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
        db_table = "courses_tag"
        ordering = ["code"]
        verbose_name = "Course Tag"
        verbose_name_plural = "Course Tags"
    def __str__(self):
        return self.code
