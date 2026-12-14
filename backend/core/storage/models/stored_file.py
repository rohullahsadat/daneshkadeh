import uuid

from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError


class StoredFile(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACTIVE = "active", "Active"
        FAILED = "failed", "Failed"
        DELETED = "deleted", "Deleted"

    class Visibility(models.TextChoices):
        PRIVATE = "private", "Private"
        PUBLIC = "public", "Public"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    

    location = models.ForeignKey(
        "storage.StorageLocation",
        on_delete=models.PROTECT,
        related_name="stored_files",
    )

    original_name = models.CharField(max_length=255)

    storage_key = models.CharField(max_length=1024)

    content_type = models.CharField(max_length=150)

    file_size = models.PositiveBigIntegerField()

    checksum = models.CharField(
        max_length=128,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PRIVATE,
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="stored_files",
    )

    module = models.CharField(max_length=100)

    resource_type = models.CharField(max_length=100)

    resource_id = models.CharField(
        max_length=100,
        blank=True,
    )

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "stored_file"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["module", "resource_type", "resource_id"],
                name="stored_file_resource_idx",
            ),
            models.Index(
                fields=["status", "created_at"],
                name="stored_file_status_date_idx",
            ),
            models.Index(
                fields=["owner", "created_at"],
                name="stored_file_owner_date_idx",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(file_size__gte=0),
                name="stored_file_size_nonnegative",
            ),
        ]
        verbose_name = "Stored File"
        verbose_name_plural = "Stored Files"
        
    def clean(self):
        super().clean()

        if not self.location_id:
            return

        if not self.location.is_active:
            raise ValidationError({
                "location": "Cannot store files in an inactive location."
            })

        if not self.location.provider.is_active:
            raise ValidationError({
                "location": "The storage provider assigned to this location is inactive."
            })

    def __str__(self):
        return self.original_name