import uuid
from django.db import models
class TagTranslation(models.Model):
    class Language(models.TextChoices):
        FARSI = "fa", "Persian"
        PASHTO = "ps", "Pashto"
        ENGLISH = "en", "English"
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    tag = models.ForeignKey(
        "courses.Tag",
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language = models.CharField(
        max_length=2,
        choices=Language.choices,
    )
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "courses_tag_translation"
        ordering = ["language", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["tag", "language"],
                name="courses_tag_language_unique",
            ),
        ]
    def __str__(self):
        return f"{self.name} ({self.language})"
