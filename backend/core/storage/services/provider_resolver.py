from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.files.storage import storages

from core.storage.models import StorageProvider
from core.storage.providers.base import BaseStorageProvider


class StorageProviderResolver:
    """
    Resolves active database storage providers
    to explicitly configured Django storage backends.
    """

    @staticmethod
    def get_provider(provider_code):
        try:
            return StorageProvider.objects.get(
                code=provider_code,
                is_active=True,
            )
        except StorageProvider.DoesNotExist:
            raise StorageProvider.DoesNotExist(
                f"Active storage provider '{provider_code}' was not found."
            )

    @staticmethod
    def get_backend(provider_code):
        provider = StorageProviderResolver.get_provider(
            provider_code
        )

        configured_backends = getattr(
            settings,
            "STORAGES",
            {},
        )

        if provider.code not in configured_backends:
            raise ImproperlyConfigured(
                f"Storage backend '{provider.code}' "
                "is not configured in Django STORAGES."
            )

        backend = storages[provider.code]

        if not isinstance(backend, BaseStorageProvider):
            raise ImproperlyConfigured(
                f"Storage backend '{provider.code}' "
                "must inherit from BaseStorageProvider."
            )

        return backend