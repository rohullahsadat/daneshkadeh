
import logging
from pathlib import PurePosixPath

from django.core.exceptions import ValidationError
from django.db import transaction

from core.storage.models import StoredFile
from core.storage.services.provider_resolver import (
    StorageProviderResolver,
)


logger = logging.getLogger(__name__)


class StorageService:
    """
    Central service for managing stored files.

    Business-level authorization must be performed by the
    calling module before accessing private files.
    """

    MAX_SIGNED_URL_EXPIRY = 3600

    @staticmethod
    def _get_backend(location):
        if not location.is_active:
            raise ValidationError(
                "The selected storage location is inactive."
            )

        if not location.provider.is_active:
            raise ValidationError(
                "The storage provider is inactive."
            )

        return StorageProviderResolver.get_backend(
            location.provider.code
        )

    @staticmethod
    def _validate_active_file(stored_file):
        if stored_file.status != StoredFile.Status.ACTIVE:
            raise ValidationError(
                "The requested file is not active."
            )

        return StorageService._get_backend(
            stored_file.location
        )

    @staticmethod
    def save_file(
        *,
        file,
        location,
        module,
        resource_type,
        owner=None,
        resource_id="",
        visibility=StoredFile.Visibility.PRIVATE,
        metadata=None,
    ):
        if not file or not hasattr(file, "size"):
            raise ValidationError("A valid file is required.")

        if not module or not resource_type:
            raise ValidationError(
                "Module and resource type are required."
            )

        if visibility not in StoredFile.Visibility.values:
            raise ValidationError("Invalid file visibility.")

        if metadata is not None and not isinstance(metadata, dict):
            raise ValidationError("Metadata must be a dictionary.")

        if file.size < 0:
            raise ValidationError("Invalid file size.")

        backend = StorageService._get_backend(location)

        original_name = file.name
        content_type = getattr(
            file,
            "content_type",
            "application/octet-stream",
        )
        file_size = file.size

        storage_name = str(
            PurePosixPath(location.base_path or "")
            / original_name
        )

        saved_key = None

        try:
            saved_key = backend.save(storage_name, file)

            with transaction.atomic():
                stored_file = StoredFile(
                    location=location,
                    original_name=original_name,
                    storage_key=saved_key,
                    content_type=content_type,
                    file_size=file_size,
                    status=StoredFile.Status.ACTIVE,
                    visibility=visibility,
                    owner=owner,
                    module=module,
                    resource_type=resource_type,
                    resource_id=str(resource_id),
                    metadata=metadata or {},
                )

                stored_file.full_clean()
                stored_file.save()

            return stored_file

        except Exception:
            if saved_key:
                try:
                    backend.delete(saved_key)
                except Exception:
                    logger.exception(
                        "Storage cleanup failed after database error. "
                        "Storage key: %s",
                        saved_key,
                    )

            raise

    @staticmethod
    def open_file(*, stored_file, mode="rb"):
        """
        Open a stored file.

        The calling module must authorize access before calling
        this method when the file is private.
        """
        if mode not in ("rb", "r"):
            raise ValidationError("Unsupported file access mode.")

        backend = StorageService._validate_active_file(
            stored_file
        )

        return backend.open(stored_file.storage_key, mode)

    @staticmethod
    def get_access_url(
        *,
        stored_file,
        expires_in=300,
    ):
        """
        Generate an access URL.

        The caller is responsible for business-level authorization.
        """
        if (
            not isinstance(expires_in, int)
            or isinstance(expires_in, bool)
            or not 1 <= expires_in <= StorageService.MAX_SIGNED_URL_EXPIRY
        ):
            raise ValidationError(
                "URL expiry must be between 1 and 3600 seconds."
            )

        backend = StorageService._validate_active_file(
            stored_file
        )

        return backend.get_access_url(
            stored_file.storage_key,
            expires_in=expires_in,
        )

    @staticmethod
    def delete_file(*, stored_file):
        """
        Delete the physical file and mark its database record deleted.

        Only the owning business module or an authorized administrator
        should call this method.
        """
        backend = StorageService._validate_active_file(
            stored_file
        )

        backend.delete(stored_file.storage_key)

        with transaction.atomic():
            stored_file.status = StoredFile.Status.DELETED
            stored_file.save(update_fields=["status", "updated_at"])

        return stored_file
