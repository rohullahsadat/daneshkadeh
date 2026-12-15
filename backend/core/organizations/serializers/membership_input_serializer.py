from rest_framework import serializers
from core.organizations.models import OrganizationMembership
class AddOrganizationMemberSerializer(serializers.Serializer):
    user_id = serializers.UUIDField()
    role = serializers.ChoiceField(
        choices=OrganizationMembership.Role.choices,
        default=OrganizationMembership.Role.MEMBER,
    )
class ChangeOrganizationMemberRoleSerializer(serializers.Serializer):
    role = serializers.ChoiceField(
        choices=OrganizationMembership.Role.choices,
    )
class TransferOrganizationOwnershipSerializer(serializers.Serializer):
    new_owner_id = serializers.UUIDField()
