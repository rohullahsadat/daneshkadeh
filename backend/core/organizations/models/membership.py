
import uuid

from django.conf import settings
from django.db import models


class OrganizationMembership(models.Model):
    class Role(models.TextChoices):
        ADMIN = "admin", "Administrator"
        MANAGER = "manager", "Manager"
        INSTRUCTOR = "instructor", "Instructor"
        MEMBER = "member", "Member"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="memberships",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organization_memberships",
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER,
    )

    is_active = models.BooleanField(default=True)

    joined_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "organizations_membership"
        ordering = ["-joined_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["organization", "user"],
                name="organizations_unique_membership",
            ),
        ]

        indexes = [
            models.Index(
                fields=["organization", "role", "is_active"],
                name="organizations_member_role_idx",
            ),
            models.Index(
                fields=["user", "is_active"],
                name="organizations_user_active_idx",
            ),
        ]

    def __str__(self):
        return f"{self.user_id} - {self.organization.name}"
