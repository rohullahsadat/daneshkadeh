import uuid
from django.db import models
class SkillTranslation(models.Model):
    class Language(models.TextChoices):
        FARSI = "fa", "Persian"
        PASHTO = "ps", "Pashto"
        ENGLISH = "en", "English"
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    skill = models.ForeignKey(
        "courses.Skill",
        on_delete=models.CASCADE,
        related_name="translations",
    )
    language = models.CharField(
        max_length=2,
        choices=Language.choices,
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "courses_skill_translation"
        ordering = ["language", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["skill", "language"],
                name="courses_skill_language_unique",
            ),
        ]
    def __str__(self):
        return f"{self.name} ({self.language})"
