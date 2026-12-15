from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import generics
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from core.organizations.serializers import (
    OrganizationSerializer,
    TransferOrganizationOwnershipSerializer,
)
from core.organizations.services import transfer_organization_ownership
class OrganizationOwnershipTransferView(generics.GenericAPIView):
    serializer_class = TransferOrganizationOwnershipSerializer
    permission_classes = [IsAuthenticated]
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            organization = transfer_organization_ownership(
                organization_id=kwargs["organization_id"],
                new_owner_id=serializer.validated_data["new_owner_id"],
                actor=request.user,
            )
        except DjangoValidationError as exc:
            message = (
                exc.messages[0]
                if hasattr(exc, "messages")
                else str(exc)
            )
            if "only the current owner" in message.lower():
                raise PermissionDenied(message)
            if "does not exist" in message.lower():
                raise NotFound(message)
            raise ValidationError(message)
        return Response(
            OrganizationSerializer(organization).data
        )
