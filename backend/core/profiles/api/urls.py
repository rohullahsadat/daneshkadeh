from django.urls import path
from core.profiles.views.my_profile_view import MyProfileView
app_name = "profiles"
urlpatterns = [
    path("me/", MyProfileView.as_view(), name="my-profile"),
]
