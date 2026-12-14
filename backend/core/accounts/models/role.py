from django.core.validators import RegexValidator
from django.db import models
class Role(models.Model):
    code = models.CharField(
        max_length=64,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^[a-z][a-z0-9_]*$",
                message="Role code must contain lowercase letters, numbers, and underscores.",
            )
        ],
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_system = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = "accounts_role"
        ordering = ["code"]
        verbose_name = "Role"
        verbose_name_plural = "Roles"
    def __str__(self):
        return self.name
