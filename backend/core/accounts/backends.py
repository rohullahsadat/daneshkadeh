from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.core.exceptions import ValidationError
from django.db.models import Q

from .validators import normalize_email, normalize_phone_number


class EmailOrPhoneBackend(ModelBackend):
    """
    Authenticate users using either email address or phone number.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        User = get_user_model()

        identifier = (
            username
            or kwargs.get("email")
            or kwargs.get("phone_number")
        )

        if not identifier or not password:
            return None

        if not isinstance(identifier, str):
            return None

        identifier = identifier.strip()

        try:
            if "@" in identifier:
                identifier = normalize_email(identifier)
                lookup = Q(email=identifier)
            else:
                identifier = normalize_phone_number(identifier)
                lookup = Q(phone_number=identifier)

            user = User._default_manager.get(lookup)

        except (ValidationError, User.DoesNotExist):
            return None

        except User.MultipleObjectsReturned:
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user

        return None