from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import generics, status
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from core.organizations.serializers import (
    AddOrganizationMemberSerializer,
    OrganizationMembershipSerializer,
)
from core.organizations.services import add_member
class OrganizationMemberCreateView(generics.GenericAPIView):
    serializer_class = AddOrganizationMemberSerializer
    permission_classes = [IsAuthenticated]
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            membership = add_member(
                organization_id=kwargs["organization_id"],
                user_id=serializer.validated_data["user_id"],
                role=serializer.validated_data["role"],
                actor=request.user,
            )
        except DjangoValidationError as exc:
            message = (
                exc.messages[0]
                if hasattr(exc, "messages")
                else str(exc)
            )
            if "cannot manage" in message.lower():
                raise PermissionDenied(message)
            if "does not exist" in message.lower():
                raise NotFound(message)
            raise ValidationError(message)
        return Response(
            OrganizationMembershipSerializer(membership).data,
            status=status.HTTP_201_CREATED,
        )
