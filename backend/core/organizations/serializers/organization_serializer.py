from rest_framework import serializers
from core.organizations.models import Organization
class OrganizationSerializer(serializers.ModelSerializer):
    owner_id = serializers.UUIDField(read_only=True)
    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "slug",
            "organization_type",
            "owner_id",
            "description",
            "website",
            "email",
            "phone",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "owner_id",
            "is_active",
            "created_at",
            "updated_at",
        ]
