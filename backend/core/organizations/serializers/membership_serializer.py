from rest_framework import serializers
from core.organizations.models import OrganizationMembership
class OrganizationMembershipSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(read_only=True)
    organization_id = serializers.UUIDField(read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)
    class Meta:
        model = OrganizationMembership
        fields = [
            "id",
            "organization_id",
            "user_id",
            "user_email",
            "role",
            "is_active",
            "joined_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "organization_id",
            "user_id",
            "user_email",
            "is_active",
            "joined_at",
            "updated_at",
        ]
