from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from core.organizations.selectors import get_user_organizations
from core.organizations.serializers import OrganizationSerializer
from core.organizations.services import create_organization
class OrganizationListCreateView(generics.ListCreateAPIView):
    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return get_user_organizations(user=self.request.user)
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        organization = create_organization(
            owner=request.user,
            name=serializer.validated_data["name"],
            slug=serializer.validated_data["slug"],
            organization_type=serializer.validated_data["organization_type"],
            description=serializer.validated_data.get("description", ""),
            website=serializer.validated_data.get("website", ""),
            email=serializer.validated_data.get("email", ""),
            phone=serializer.validated_data.get("phone", ""),
        )
        response_serializer = self.get_serializer(organization)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )
