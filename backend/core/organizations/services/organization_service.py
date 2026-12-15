from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from core.organizations.models import Organization, OrganizationMembership
@transaction.atomic
def create_organization(
    *,
    name,
    slug,
    owner,
    organization_type=Organization.OrganizationType.INSTITUTE,
    description="",
    website="",
    email="",
    phone="",
):
    if not owner or not owner.pk:
        raise ValidationError("The organization owner must be a saved user.")
    User = get_user_model()
    try:
        locked_owner = User.objects.select_for_update().get(pk=owner.pk)
    except User.DoesNotExist:
        raise ValidationError("The organization owner does not exist.")
    if not locked_owner.is_active:
        raise ValidationError("An inactive user cannot own an organization.")
    organization = Organization(
        name=name,
        slug=slug,
        owner=locked_owner,
        organization_type=organization_type,
        description=description,
        website=website,
        email=email,
        phone=phone,
    )
    organization.full_clean()
    try:
        organization.save()
        membership = OrganizationMembership(
            organization=organization,
            user=locked_owner,
            role=OrganizationMembership.Role.ADMIN,
            is_active=True,
        )
        membership.full_clean()
        membership.save()
    except IntegrityError as exc:
        raise ValidationError(
            "The organization or owner membership conflicts with existing data."
        ) from exc
    return organization
