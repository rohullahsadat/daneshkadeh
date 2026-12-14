from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone
from .role import Role
class UserRole(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="role_assignments",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="user_assignments",
    )
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_role_assignments",
    )
    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="revoked_role_assignments",
    )
    granted_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revocation_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "accounts_user_role"
        ordering = ["-granted_at"]
        verbose_name = "User Role Assignment"
        verbose_name_plural = "User Role Assignments"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "role"],
                condition=Q(revoked_at__isnull=True),
                name="accounts_unique_active_user_role",
            ),
            models.CheckConstraint(
                condition=(
                    Q(expires_at__isnull=True)
                    | Q(expires_at__gt=models.F("granted_at"))
                ),
                name="accounts_role_expiry_after_grant",
            ),
            models.CheckConstraint(
                condition=(
                    Q(revoked_at__isnull=True)
                    | Q(revoked_at__gte=models.F("granted_at"))
                ),
                name="accounts_role_revocation_after_grant",
            ),
        ]
        indexes = [
            models.Index(
                fields=["user", "revoked_at"],
                name="accounts_user_role_status_idx",
            ),
            models.Index(
                fields=["role", "revoked_at"],
                name="accounts_role_status_idx",
            ),
            models.Index(
                fields=["expires_at"],
                name="accounts_role_expiry_idx",
            ),
        ]
    def clean(self):
        super().clean()
        if self.expires_at and self.expires_at <= self.granted_at:
            raise ValidationError(
                {"expires_at": "Expiry must be later than the grant date."}
            )
        if self.revoked_at and self.revoked_at < self.granted_at:
            raise ValidationError(
                {"revoked_at": "Revocation cannot precede the grant date."}
            )
       
    @property
    def is_effective(self):
        now = timezone.now()
        return (
            self.revoked_at is None
            and self.role.is_active
            and (self.expires_at is None or self.expires_at > now)
        )
    def __str__(self):
        return f"{self.user_id} - {self.role.code}"
