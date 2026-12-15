from rest_framework import generics
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated
from core.organizations.selectors import get_user_organizations
from core.organizations.serializers import OrganizationSerializer
class OrganizationDetailView(generics.RetrieveAPIView):
    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "id"
    lookup_url_kwarg = "organization_id"
    def get_queryset(self):
        return get_user_organizations(user=self.request.user)
    def get_object(self):
        organization = super().get_object()
        if not organization.is_active:
            raise NotFound("Organization not found.")
        return organization
