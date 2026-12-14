
from abc import ABC, abstractmethod

from django.core.files.storage import Storage


class BaseStorageProvider(Storage, ABC):
    """
    Common contract for all Daneshkadeh storage providers.

    Every provider must implement Django's storage operations
    and provide a controlled method for accessing stored files.
    """

    @property
    @abstractmethod
    def provider_code(self) -> str:
        """
        Unique provider identifier.

        Examples:
            local
            s3
            private_cloud
        """
        raise NotImplementedError

    @abstractmethod
    def get_access_url(self, name, *, expires_in=None):
        """
        Return an access URL for a stored file.

        expires_in:
            Optional URL expiration time in seconds.

        Public and private access policies must be enforced
        by the storage service before this method is called.
        """
        raise NotImplementedError

    def url(self, name):
        """
        Django-compatible URL interface.
        """
        return self.get_access_url(name)
