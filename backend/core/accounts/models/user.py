import uuid
from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone
from ..managers import UserManager
from ..validators import normalize_email, normalize_phone_number
class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    email = models.EmailField(
        max_length=254,
        unique=True,
        null=True,
        blank=True,
    )
    phone_number = models.CharField(
        max_length=16,
        unique=True,
        null=True,
        blank=True,
    )
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    class Meta:
        db_table = "accounts_user"
        ordering = ["-date_joined"]
        verbose_name = "User"
        verbose_name_plural = "Users"
        constraints = [
            models.CheckConstraint(
                condition=(
                    (Q(email__isnull=False) & ~Q(email=""))
                    | (Q(phone_number__isnull=False) & ~Q(phone_number=""))
                ),
                name="accounts_user_has_contact",
            ),
            models.CheckConstraint(
                condition=(
                    Q(email_verified=False)
                    | (Q(email__isnull=False) & ~Q(email=""))
                ),
                name="accounts_user_email_verified_has_email",
            ),
            models.CheckConstraint(
                condition=(
                    Q(phone_verified=False)
                    | (Q(phone_number__isnull=False) & ~Q(phone_number=""))
                ),
                name="accounts_user_phone_verified_has_phone",
            ),
        ]
    def clean(self):
        super().clean()
        self.email = normalize_email(self.email)
        self.phone_number = normalize_phone_number(self.phone_number)
        if not self.email and not self.phone_number:
            raise ValidationError(
                "At least one of email or phone number is required."
            )
        if self.email_verified and not self.email:
            raise ValidationError(
                "An email address is required for email verification."
            )
        if self.phone_verified and not self.phone_number:
            raise ValidationError(
                "A phone number is required for phone verification."
            )
    def save(self, *args, **kwargs):
        self.email = normalize_email(self.email)
        self.phone_number = normalize_phone_number(self.phone_number)
        super().save(*args, **kwargs)
    def __str__(self):
        return self.email or self.phone_number or str(self.id)
