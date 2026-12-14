import uuid
from django.core.exceptions import ValidationError
from django.db import models
class CourseMedia(models.Model):
    class MediaType(models.TextChoices):
        THUMBNAIL = "thumbnail", "Thumbnail"
        COVER = "cover", "Cover"
        PROMO_VIDEO = "promo_video", "Promotional Video"
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    version = models.ForeignKey(
        "courses.CourseVersion",
        on_delete=models.CASCADE,
        related_name="media",
    )
    stored_file = models.ForeignKey(
        "storage.StoredFile",
        on_delete=models.PROTECT,
        related_name="course_media",
    )
    media_type = models.CharField(
        max_length=20,
        choices=MediaType.choices,
    )
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "courses_course_media"
        ordering = ["sort_order"]
        indexes = [
            models.Index(
                fields=["version", "media_type"],
                name="courses_media_version_type_idx",
            ),
        ]
    def _ensure_version_editable(self):
        if self.version.status in {"published", "rejected"}:
            raise ValidationError(
                "Media of published or rejected versions is immutable."
            )
    def save(self, *args, **kwargs):
        self._ensure_version_editable()
        self.full_clean()
        super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        self._ensure_version_editable()
        return super().delete(*args, **kwargs)
    def __str__(self):
        return f"{self.version} - {self.media_type}"
