from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone
from core.accounts.models import Role, UserRole
@transaction.atomic
def grant_role(*, user, role_code, granted_by=None, expires_at=None):
    if not user.pk:
        raise ValidationError("The user must be saved before assigning a role.")
    User = get_user_model()
    try:
        locked_user = User.objects.select_for_update().get(pk=user.pk)
    except User.DoesNotExist:
        raise ValidationError("The requested user does not exist.")
    if not locked_user.is_active:
        raise ValidationError("Cannot assign a role to an inactive user.")
    try:
        role = Role.objects.get(code=role_code, is_active=True)
    except Role.DoesNotExist:
        raise ValidationError("The requested role does not exist or is inactive.")
    now = timezone.now()
    if expires_at is not None and expires_at <= now:
        raise ValidationError("Role expiration must be in the future.")
    existing = (
        UserRole.objects.select_for_update()
        .filter(
            user=locked_user,
            role=role,
            revoked_at__isnull=True,
        )
        .first()
    )
    if existing:
        if existing.expires_at is None or existing.expires_at > now:
            raise ValidationError("This user already has this role.")
        existing.revoked_at = now
        existing.revocation_reason = (
            "Automatically closed after expiration."
        )
        existing.save(
            update_fields=[
                "revoked_at",
                "revocation_reason",
                "updated_at",
            ]
        )
    assignment = UserRole(
        user=locked_user,
        role=role,
        granted_by=granted_by,
        granted_at=now,
        expires_at=expires_at,
    )
    assignment.full_clean()
    try:
        with transaction.atomic():
            assignment.save()
    except IntegrityError as exc:
        raise ValidationError(
            "This role assignment conflicts with an existing assignment."
        ) from exc
    return assignment
@transaction.atomic
def revoke_role(*, assignment_id, revoked_by, reason=""):
    try:
        assignment = (
            UserRole.objects.select_for_update()
            .get(pk=assignment_id)
        )
    except UserRole.DoesNotExist:
        raise ValidationError("The requested role assignment does not exist.")
    if assignment.revoked_at is not None:
        raise ValidationError("This role has already been revoked.")
    now = timezone.now()
    assignment.revoked_at = now
    assignment.revoked_by = revoked_by
    assignment.revocation_reason = reason
    assignment.full_clean()
    assignment.save(
        update_fields=[
            "revoked_at",
            "revoked_by",
            "revocation_reason",
            "updated_at",
        ]
    )
    return assignment
