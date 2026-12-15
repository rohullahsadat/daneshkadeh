from core.profiles.models import Profile
def get_profile_by_user(*, user):
    return Profile.objects.select_related("user").filter(user=user).first()
def get_public_profile(*, profile_id):
    return Profile.objects.select_related("user").filter(
        pk=profile_id,
        is_public=True,
    ).first()
