from django.core.exceptions import ValidationError
from django.db import models
from .permission import Permission
from .role import Role
class RolePermission(models.Model):
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="permission_assignments",
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.PROTECT,
        related_name="role_assignments",
    )
    granted_at = models.DateTimeField(auto_now_add=True)
    granted_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_permission_assignments",
    )
    class Meta:
        db_table = "accounts_role_permission"
        ordering = ["role_id", "permission_id"]
        verbose_name = "Role Permission"
        verbose_name_plural = "Role Permissions"
        constraints = [
            models.UniqueConstraint(
                fields=["role", "permission"],
                name="accounts_unique_role_permission",
            ),
        ]
        indexes = [
            models.Index(
                fields=["permission"],
                name="accounts_perm_role_lookup_idx",
            ),
        ]
    def clean(self):
        super().clean()
        if self.role_id and self.permission_id:
            if not self.role.is_active:
                raise ValidationError(
                    {"role": "Cannot assign permissions to an inactive role."}
                )
            if not self.permission.is_active:
                raise ValidationError(
                    {"permission": "Cannot assign an inactive permission."}
                )
    def __str__(self):
        return f"{self.role.code} -> {self.permission.code}"
