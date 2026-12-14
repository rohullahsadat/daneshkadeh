from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from core.accounts.models import Permission, Role, RolePermission


@transaction.atomic
def grant_permission_to_role(
    *,
    role_id,
    permission_id,
    granted_by=None,
):
    try:
        role = (
            Role.objects.select_for_update()
            .get(pk=role_id)
        )
    except Role.DoesNotExist:
        raise ValidationError("The requested role does not exist.")

    if not role.is_active:
        raise ValidationError(
            "Cannot assign permissions to an inactive role."
        )

    try:
        permission = (
            Permission.objects.select_for_update()
            .get(pk=permission_id)
        )
    except Permission.DoesNotExist:
        raise ValidationError(
            "The requested permission does not exist."
        )

    if not permission.is_active:
        raise ValidationError(
            "Cannot assign an inactive permission."
        )

    assignment = RolePermission(
        role=role,
        permission=permission,
        granted_by=granted_by,
    )

    assignment.full_clean()

    try:
        with transaction.atomic():
            assignment.save()
    except IntegrityError as exc:
        raise ValidationError(
            "This permission is already assigned to the role."
        ) from exc

    return assignment


@transaction.atomic
def revoke_permission_from_role(
    *,
    role_id,
    permission_id,
):
    try:
        assignment = (
            RolePermission.objects.select_for_update()
            .get(
                role_id=role_id,
                permission_id=permission_id,
            )
        )
    except RolePermission.DoesNotExist:
        raise ValidationError(
            "The requested role permission assignment does not exist."
        )

    assignment.delete()

    return True