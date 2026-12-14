from django.contrib.auth.base_user import BaseUserManager
from .validators import normalize_email, normalize_phone_number
class UserManager(BaseUserManager):
    use_in_migrations = True
    def _create_user(self, email=None, phone_number=None, password=None, **extra_fields):
        email = normalize_email(email)
        phone_number = normalize_phone_number(phone_number)
        if not email and not phone_number:
            raise ValueError("An email address or phone number is required.")
        if not password:
            raise ValueError("A password is required.")
        user = self.model(
            email=email,
            phone_number=phone_number,
            **extra_fields,
        )
        user.set_password(password)
        user.full_clean()
        user.save(using=self._db)
        return user
    def create_user(self, email=None, phone_number=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        if extra_fields["is_staff"] or extra_fields["is_superuser"]:
            raise ValueError("Regular users cannot be staff or superusers.")
        return self._create_user(
            email=email,
            phone_number=phone_number,
            password=password,
            **extra_fields,
        )
    def create_superuser(self, email=None, phone_number=None, password=None, **extra_fields):
        if not email:
            raise ValueError("A superuser must have an email address.")
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        if extra_fields["is_staff"] is not True:
            raise ValueError("A superuser must have is_staff=True.")
        if extra_fields["is_superuser"] is not True:
            raise ValueError("A superuser must have is_superuser=True.")
        return self._create_user(
            email=email,
            phone_number=phone_number,
            password=password,
            **extra_fields,
        )
