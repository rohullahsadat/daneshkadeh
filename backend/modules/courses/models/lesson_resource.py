import uuid
from django.core.exceptions import ValidationError
from django.db import models
class LessonResource(models.Model):
    class ResourceType(models.TextChoices):
        PDF = "pdf", "PDF"
        DOCUMENT = "document", "Document"
        PRESENTATION = "presentation", "Presentation"
        SPREADSHEET = "spreadsheet", "Spreadsheet"
        ARCHIVE = "archive", "Archive"
        OTHER = "other", "Other"
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    lesson = models.ForeignKey(
        "courses.CourseLesson",
        on_delete=models.CASCADE,
        related_name="resources",
    )
    stored_file = models.ForeignKey(
        "storage.StoredFile",
        on_delete=models.PROTECT,
        related_name="lesson_resources",
    )
    title = models.CharField(max_length=200)
    resource_type = models.CharField(
        max_length=20,
        choices=ResourceType.choices,
        default=ResourceType.OTHER,
    )
    sort_order = models.PositiveIntegerField(default=0)
    is_downloadable = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "courses_lesson_resource"
        ordering = ["sort_order"]
        constraints = [
            models.UniqueConstraint(
                fields=["lesson", "stored_file"],
                name="courses_unique_lesson_resource",
            ),
        ]
    def _ensure_version_editable(self):
        status = self.lesson.section.version.status
        if status in ("published", "rejected"):
            raise ValidationError(
                "Resources of published or rejected versions cannot be changed."
            )
    def save(self, *args, **kwargs):
        self._ensure_version_editable()
        self.full_clean()
        return super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        self._ensure_version_editable()
        return super().delete(*args, **kwargs)
    def __str__(self):
        return self.title
