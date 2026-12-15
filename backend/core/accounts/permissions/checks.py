import re
from django.db.models import Q
from django.utils import timezone
from core.accounts.models import RolePermission
PERMISSION_PART_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")
def has_permission(user, permission_code):
    if not user or not getattr(user, "is_authenticated", False):
        return False
    if not user.is_active:
        return False
    if not isinstance(permission_code, str):
        return False
    parts = permission_code.split(".")
    if len(parts) != 2:
        return False
    module, action = parts
    if not PERMISSION_PART_PATTERN.fullmatch(module):
        return False
    if not PERMISSION_PART_PATTERN.fullmatch(action):
        return False
    if user.is_superuser:
        return True
    now = timezone.now()
    return RolePermission.objects.filter(
        role__user_assignments__user_id=user.pk,
        role__user_assignments__revoked_at__isnull=True,
        role__user_assignments__role__is_active=True,
        permission__module=module,
        permission__action=action,
        permission__is_active=True,
    ).filter(
        Q(role__user_assignments__expires_at__isnull=True)
        | Q(role__user_assignments__expires_at__gt=now)
    ).exists()
def has_all_permissions(user, permission_codes):
    if not permission_codes:
        return False
    return all(
        has_permission(user, code)
        for code in permission_codes
    )
def has_any_permission(user, permission_codes):
    if not permission_codes:
        return False
    return any(
        has_permission(user, code)
        for code in permission_codes
    )
