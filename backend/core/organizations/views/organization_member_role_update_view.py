from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import generics
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from core.organizations.serializers import (
    ChangeOrganizationMemberRoleSerializer,
    OrganizationMembershipSerializer,
)
from core.organizations.services import change_member_role
class OrganizationMemberRoleUpdateView(generics.GenericAPIView):
    serializer_class = ChangeOrganizationMemberRoleSerializer
    permission_classes = [IsAuthenticated]
    def patch(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            membership = change_member_role(
                membership_id=kwargs["membership_id"],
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
            OrganizationMembershipSerializer(membership).data
        )
