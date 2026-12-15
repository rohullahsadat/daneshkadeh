from core.organizations.models import OrganizationMembership
def is_organization_owner(*, user, organization):
    if not user or not getattr(user, "is_authenticated", False):
        return False
    return (
        user.is_active
        and organization.owner_id == user.pk
        and organization.is_active
    )
def is_organization_admin(*, user, organization):
    if not user or not getattr(user, "is_authenticated", False):
        return False
    if not user.is_active or not organization.is_active:
        return False
    if organization.owner_id == user.pk:
        return True
    return OrganizationMembership.objects.filter(
        organization=organization,
        user=user,
        role=OrganizationMembership.Role.ADMIN,
        is_active=True,
    ).exists()
def has_organization_access(*, user, organization):
    if not user or not getattr(user, "is_authenticated", False):
        return False
    if not user.is_active or not organization.is_active:
        return False
    if organization.owner_id == user.pk:
        return True
    return OrganizationMembership.objects.filter(
        organization=organization,
        user=user,
        is_active=True,
    ).exists()
def can_manage_organization_members(*, user, organization):
    if is_organization_owner(user=user, organization=organization):
        return True
    if not user or not getattr(user, "is_authenticated", False):
        return False
    if not user.is_active or not organization.is_active:
        return False
    return OrganizationMembership.objects.filter(
        organization=organization,
        user=user,
        role__in=[
            OrganizationMembership.Role.ADMIN,
            OrganizationMembership.Role.MANAGER,
        ],
        is_active=True,
    ).exists()
def can_manage_organization(*, user, organization):
    return is_organization_owner(
        user=user,
        organization=organization,
    )
