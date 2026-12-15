from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from core.organizations.models import Organization, OrganizationMembership
@transaction.atomic
def transfer_organization_ownership(
    *,
    organization_id,
    new_owner_id,
    actor,
):
    if not actor or not getattr(actor, "is_authenticated", False):
        raise ValidationError("Authentication is required.")
    if not actor.is_active:
        raise ValidationError(
            "Inactive users cannot transfer ownership."
        )
    try:
        organization = Organization.objects.select_for_update().get(
            pk=organization_id,
            is_active=True,
        )
    except Organization.DoesNotExist:
        raise ValidationError(
            "The organization does not exist or is inactive."
        )
    if organization.owner_id != actor.pk:
        raise ValidationError(
            "Only the current owner can transfer ownership."
        )
    if str(new_owner_id) == str(actor.pk):
        raise ValidationError(
            "The new owner must be a different user."
        )
    User = get_user_model()
    try:
        new_owner = User.objects.select_for_update().get(
            pk=new_owner_id,
            is_active=True,
        )
    except User.DoesNotExist:
        raise ValidationError(
            "The new owner does not exist or is inactive."
        )
    try:
        new_owner_membership = (
            OrganizationMembership.objects.select_for_update().get(
                organization=organization,
                user=new_owner,
                is_active=True,
            )
        )
    except OrganizationMembership.DoesNotExist:
        raise ValidationError(
            "The new owner must be an active organization member."
        )
    try:
        old_owner_membership = (
            OrganizationMembership.objects.select_for_update().get(
                organization=organization,
                user=actor,
            )
        )
    except OrganizationMembership.DoesNotExist:
        raise ValidationError(
            "The current owner's membership is missing."
        )
    old_owner_membership.role = OrganizationMembership.Role.ADMIN
    old_owner_membership.is_active = True
    old_owner_membership.full_clean()
    old_owner_membership.save(
        update_fields=["role", "is_active", "updated_at"]
    )
    new_owner_membership.role = OrganizationMembership.Role.ADMIN
    new_owner_membership.full_clean()
    new_owner_membership.save(
        update_fields=["role", "updated_at"]
    )
    organization.owner = new_owner
    organization.full_clean()
    organization.save(
        update_fields=["owner", "updated_at"]
    )
    return organization
