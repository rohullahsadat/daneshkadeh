from django.core.validators import RegexValidator
from django.db import models


class Permission(models.Model):
    module = models.CharField(
        max_length=64,
        validators=[
            RegexValidator(
                regex=r"^[a-z][a-z0-9_]*$",
                message="Module must use lowercase letters, numbers, and underscores.",
            )
        ],
    )

    action = models.CharField(
        max_length=64,
        validators=[
            RegexValidator(
                regex=r"^[a-z][a-z0-9_]*$",
                message="Action must use lowercase letters, numbers, and underscores.",
            )
        ],
    )

    name = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    is_system = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "accounts_permission"

        ordering = ["module", "action"]

        verbose_name = "Permission"
        verbose_name_plural = "Permissions"

        constraints = [
            models.UniqueConstraint(
                fields=["module", "action"],
                name="accounts_unique_module_action",
            ),
        ]

        indexes = [
            models.Index(
                fields=["module", "is_active"],
                name="accounts_perm_module_idx",
            ),
            models.Index(
                fields=["is_active"],
                name="accounts_perm_active_idx",
            ),
        ]

    @property
    def code(self):
        return f"{self.module}.{self.action}"

    def __str__(self):
        return self.code