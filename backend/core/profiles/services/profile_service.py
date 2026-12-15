from django.db import transaction
from core.profiles.models import Profile
@transaction.atomic
def create_profile(*, user, **validated_data):
    profile, created = Profile.objects.get_or_create(
        user=user,
        defaults=validated_data,
    )
    return profile
