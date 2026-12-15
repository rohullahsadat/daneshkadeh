from rest_framework import serializers
from core.profiles.models import Profile
class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = [
            "id",
            "first_name",
            "last_name",
            "display_name",
            "avatar",
            "bio",
            "country",
            "city",
            "preferred_language",
            "gender",
            "website",
            "is_public",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
