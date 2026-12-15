from django.core.exceptions import ValidationError
from rest_framework import generics
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.permissions import IsAuthenticated
from core.organizations.permissions import can_manage_organization_members
from core.organizations.selectors import (
    get_organization_by_id,
    get_organization_members,
)
from core.organizations.serializers import OrganizationMembershipSerializer
class OrganizationMembersView(generics.ListAPIView):
    serializer_class = OrganizationMembershipSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        try:
            organization = get_organization_by_id(
                organization_id=self.kwargs["organization_id"]
            )
        except ValidationError:
            raise NotFound("Organization not found.")
        if not organization.is_active:
            raise NotFound("Organization not found.")
        if not can_manage_organization_members(
            self.request.user,
            organization,
        ):
            raise PermissionDenied(
                "You cannot view this organization's members."
            )
        return get_organization_members(
            organization_id=organization.id
        )
