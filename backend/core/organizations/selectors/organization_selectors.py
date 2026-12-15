from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from core.organizations.models import Organization, OrganizationMembership
def get_organization_by_id(*, organization_id):
    try:
        return Organization.objects.get(pk=organization_id)
    except Organization.DoesNotExist:
        raise ValidationError("The organization does not exist.")
def get_active_organizations():
    return Organization.objects.filter(is_active=True)
def get_user_organizations(*, user):
    if not user or not getattr(user, "is_authenticated", False):
        return Organization.objects.none()
    return Organization.objects.filter(
        Q(owner=user)
        | Q(
            memberships__user=user,
            memberships__is_active=True,
        ),
        is_active=True,
    ).distinct()
def get_organization_members(*, organization_id, include_inactive=False):
    memberships = OrganizationMembership.objects.filter(
        organization_id=organization_id,
    ).select_related("user", "organization")
    if not include_inactive:
        memberships = memberships.filter(is_active=True)
    return memberships
def get_organization_summary(*, organization_id):
    try:
        return (
            Organization.objects.filter(pk=organization_id)
            .annotate(
                active_member_count=Count(
                    "memberships",
                    filter=Q(memberships__is_active=True),
                    distinct=True,
                )
            )
            .get()
        )
    except Organization.DoesNotExist:
        raise ValidationError("The organization does not exist.")
