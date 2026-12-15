from django.contrib import admin
from django.urls import include, path
urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "api/v1/organizations/",
        include("core.organizations.api.urls"),
    ),
    path(
        "api/v1/profiles/",
        include("core.profiles.api.urls"),
    ),
]
