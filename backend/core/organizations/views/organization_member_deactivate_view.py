from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import generics
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from core.organizations.serializers import OrganizationMembershipSerializer
from core.organizations.services import deactivate_member
class OrganizationMemberDeactivateView(generics.GenericAPIView):
    serializer_class = OrganizationMembershipSerializer
    permission_classes = [IsAuthenticated]
    def post(self, request, *args, **kwargs):
        try:
            membership = deactivate_member(
                membership_id=kwargs["membership_id"],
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
