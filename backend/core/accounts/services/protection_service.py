from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from core.accounts.models import Permission, Role


def _require_superuser(actor):
    if (
        not actor
        or not getattr(actor, "is_authenticated", False)
        or not actor.is_active
        or not actor.is_superuser
    ):
        raise PermissionDenied(
            "Only an active superuser can manage system records."
        )


@transaction.atomic
def deactivate_role(*, role_id, actor):
    _require_superuser(actor)

    try:
        role = Role.objects.select_for_update().get(pk=role_id)
    except Role.DoesNotExist:
        raise ValidationError("The requested role does not exist.")

    if role.is_system:
        raise ValidationError(
            "System roles cannot be deactivated."
        )

    if not role.is_active:
        return role

    role.is_active = False
    role.save(update_fields=["is_active", "updated_at"])

    return role


@transaction.atomic
def deactivate_permission(*, permission_id, actor):
    _require_superuser(actor)

    try:
        permission = (
            Permission.objects.select_for_update()
            .get(pk=permission_id)
        )
    except Permission.DoesNotExist:
        raise ValidationError(
            "The requested permission does not exist."
        )

    if permission.is_system:
        raise ValidationError(
            "System permissions cannot be deactivated."
        )

    if not permission.is_active:
        return permission

    permission.is_active = False
    permission.save(update_fields=["is_active", "updated_at"])

    return permission