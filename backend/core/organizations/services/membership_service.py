from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from core.organizations.models import Organization, OrganizationMembership
def _get_manageable_organization(*, organization_id, actor):
    if not actor or not getattr(actor, "is_authenticated", False):
        raise ValidationError("Authentication is required.")
    if not actor.is_active:
        raise ValidationError("Inactive users cannot manage organizations.")
    try:
        organization = Organization.objects.select_for_update().get(
            pk=organization_id,
            is_active=True,
        )
    except Organization.DoesNotExist:
        raise ValidationError(
            "The organization does not exist or is inactive."
        )
    if organization.owner_id == actor.pk:
        return organization
    can_manage = OrganizationMembership.objects.filter(
        organization=organization,
        user=actor,
        role__in=[
            OrganizationMembership.Role.ADMIN,
            OrganizationMembership.Role.MANAGER,
        ],
        is_active=True,
    ).exists()
    if not can_manage:
        raise ValidationError("You cannot manage this organization.")
    return organization
def _get_actor_role(*, organization, actor):
    if organization.owner_id == actor.pk:
        return "owner"
    return (
        OrganizationMembership.objects.filter(
            organization=organization,
            user=actor,
            is_active=True,
        )
        .values_list("role", flat=True)
        .first()
    )
@transaction.atomic
def add_member(*, organization_id, user_id, role, actor):
    organization = _get_manageable_organization(
        organization_id=organization_id,
        actor=actor,
    )
    if role not in OrganizationMembership.Role.values:
        raise ValidationError("Invalid organization role.")
    actor_role = _get_actor_role(
        organization=organization,
        actor=actor,
    )
    if role == OrganizationMembership.Role.ADMIN:
        if actor_role != "owner":
            raise ValidationError(
                "Only the owner can appoint an administrator."
            )
    if role == OrganizationMembership.Role.MANAGER:
        if actor_role not in [
            "owner",
            OrganizationMembership.Role.ADMIN,
        ]:
            raise ValidationError(
                "Only the owner or an administrator can appoint a manager."
            )
    User = get_user_model()
    try:
        user = User.objects.select_for_update().get(
            pk=user_id,
            is_active=True,
        )
    except User.DoesNotExist:
        raise ValidationError("The user does not exist or is inactive.")
    membership = (
        OrganizationMembership.objects.select_for_update()
        .filter(
            organization=organization,
            user=user,
        )
        .first()
    )
    if membership:
        if membership.is_active:
            raise ValidationError(
                "This user is already an active member."
            )
        membership.role = role
        membership.is_active = True
        membership.full_clean()
        membership.save(
            update_fields=["role", "is_active", "updated_at"]
        )
        return membership
    membership = OrganizationMembership(
        organization=organization,
        user=user,
        role=role,
    )
    membership.full_clean()
    membership.save()
    return membership
@transaction.atomic
def change_member_role(*, membership_id, role, actor):
    if role not in OrganizationMembership.Role.values:
        raise ValidationError("Invalid organization role.")
    try:
        membership = (
            OrganizationMembership.objects.select_for_update()
            .select_related("organization")
            .get(pk=membership_id)
        )
    except OrganizationMembership.DoesNotExist:
        raise ValidationError("The membership does not exist.")
    organization = _get_manageable_organization(
        organization_id=membership.organization_id,
        actor=actor,
    )
    if membership.user_id == organization.owner_id:
        raise ValidationError(
            "The organization owner's role cannot be changed."
        )
    actor_role = _get_actor_role(
        organization=organization,
        actor=actor,
    )
    admin_role = OrganizationMembership.Role.ADMIN
    manager_role = OrganizationMembership.Role.MANAGER
    if (
        membership.role == admin_role or role == admin_role
    ) and actor_role != "owner":
        raise ValidationError(
            "Only the owner can manage administrator roles."
        )
    if (
        membership.role == manager_role or role == manager_role
    ) and actor_role not in ["owner", admin_role]:
        raise ValidationError(
            "Only the owner or an administrator can manage manager roles."
        )
    membership.role = role
    membership.full_clean()
    membership.save(update_fields=["role", "updated_at"])
    return membership
@transaction.atomic
def deactivate_member(*, membership_id, actor):
    try:
        membership = (
            OrganizationMembership.objects.select_for_update()
            .select_related("organization")
            .get(
                pk=membership_id,
                is_active=True,
            )
        )
    except OrganizationMembership.DoesNotExist:
        raise ValidationError(
            "The active membership does not exist."
        )
    organization = _get_manageable_organization(
        organization_id=membership.organization_id,
        actor=actor,
    )
    if membership.user_id == organization.owner_id:
        raise ValidationError(
            "The organization owner cannot be deactivated."
        )
    actor_role = _get_actor_role(
        organization=organization,
        actor=actor,
    )
    if membership.role == OrganizationMembership.Role.ADMIN:
        if actor_role != "owner":
            raise ValidationError(
                "Only the owner can deactivate an administrator."
            )
    if membership.role == OrganizationMembership.Role.MANAGER:
        if actor_role not in [
            "owner",
            OrganizationMembership.Role.ADMIN,
        ]:
            raise ValidationError(
                "Only the owner or an administrator can deactivate a manager."
            )
    membership.is_active = False
    membership.save(update_fields=["is_active", "updated_at"])
    return membership
