

from django.core.exceptions import ImproperlyConfigured
from django.core.files.storage import FileSystemStorage

from core.storage.providers.base import BaseStorageProvider


class LocalStorageProvider(BaseStorageProvider):
    """
    Local filesystem storage provider.
    """

    def __init__(
        self,
        location=None,
        base_url=None,
        **kwargs,
    ):
        if not location:
            raise ImproperlyConfigured(
                "Local storage location is required."
            )

        self._storage = FileSystemStorage(
            location=location,
            base_url=base_url,
            **kwargs,
        )

    @property
    def provider_code(self):
        return "local"

    def _open(self, name, mode="rb"):
        return self._storage.open(name, mode)

    def _save(self, name, content):
        return self._storage.save(name, content)

    def delete(self, name):
        return self._storage.delete(name)

    def exists(self, name):
        return self._storage.exists(name)

    def size(self, name):
        return self._storage.size(name)

    def listdir(self, path):
        return self._storage.listdir(path)

    def get_access_url(self, name, *, expires_in=None):
        raise ImproperlyConfigured(
        "Local storage does not support signed access URLs. "
        "Use an authorized application download endpoint."
    )
    def path(self, name):
        return self._storage.path(name)

    def get_valid_name(self, name):
        return self._storage.get_valid_name(name)

    def get_available_name(self, name, max_length=None):
        return self._storage.get_available_name(
            name,
            max_length=max_length,
        )
