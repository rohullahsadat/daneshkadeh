
from django.core.validators import RegexValidator
from django.db import models


class StorageProvider(models.Model):

    class ProviderType(models.TextChoices):
        LOCAL = "local", "Local Storage"
        S3 = "s3", "S3 Compatible"
        CLOUD = "cloud", "Cloud Storage"
        PRIVATE = "private", "Private Storage"

    code = models.CharField(
        max_length=64,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^[a-z][a-z0-9_]*$",
                message="Provider code must use lowercase letters, numbers, and underscores.",
            )
        ],
    )

    name = models.CharField(max_length=150)

    provider_type = models.CharField(
        max_length=20,
        choices=ProviderType.choices,
    )

    description = models.TextField(blank=True)

    configuration = models.JSONField(
        default=dict,
        blank=True,
        help_text="Non-sensitive provider configuration only.",
    )

    credentials_reference = models.CharField(
        max_length=150,
        blank=True,
        help_text="Reference to environment variables or a secrets manager.",
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "storage_provider"
        ordering = ["name"]
        verbose_name = "Storage Provider"
        verbose_name_plural = "Storage Providers"

    def __str__(self):
        return f"{self.name} ({self.code})"
