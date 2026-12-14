from django.db import models
from django.core.validators import RegexValidator

class StorageLocation(models.Model):

    class Purpose(models.TextChoices):
        COURSE_VIDEO = "course_video", "Course Videos"
        COURSE_AUDIO = "course_audio", "Course Audio"
        COURSE_RESOURCE = "course_resource", "Course Resources"
        STUDENT_SUBMISSION = "student_submission", "Student Submissions"
        CERTIFICATE = "certificate", "Certificates"
        USER_AVATAR = "user_avatar", "User Avatars"
        DIGITAL_LIBRARY = "digital_library", "Digital Library"
        EVENT_MEDIA = "event_media", "Event Media"

    code = models.CharField(
    max_length=64,
    unique=True,
    validators=[
        RegexValidator(
            regex=r"^[a-z][a-z0-9_]*$",
            message="Location code must use lowercase letters, numbers, and underscores.",
        )
    ],
)

    name = models.CharField(max_length=150)

    purpose = models.CharField(
        max_length=40,
        choices=Purpose.choices,
        unique=True,
    )

    provider = models.ForeignKey(
        "storage.StorageProvider",
        on_delete=models.PROTECT,
        related_name="locations",
    )

    container_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Bucket or container name, if required by the provider.",
    )

    base_path = models.CharField(
        max_length=500,
        blank=True,
    )

    is_active = models.BooleanField(default=True)

    is_private = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "storage_location"
        ordering = ["name"]
        verbose_name = "Storage Location"
        verbose_name_plural = "Storage Locations"
        
    def clean(self):
        super().clean()

        if self.provider_id and not self.provider.is_active:
            from django.core.exceptions import ValidationError

            raise ValidationError({
                "provider": "Cannot assign an inactive storage provider."
            })

    def __str__(self):
        return f"{self.name} ({self.code})"