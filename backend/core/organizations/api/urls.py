from django.urls import path
from core.organizations.views import (
    OrganizationListCreateView,
    OrganizationDetailView,
    OrganizationMembersView,
    OrganizationMemberCreateView,
    OrganizationMemberRoleUpdateView,
    OrganizationMemberDeactivateView,
    OrganizationOwnershipTransferView,
)
app_name = "organizations"
urlpatterns = [
    path(
        "",
        OrganizationListCreateView.as_view(),
        name="organization-list-create",
    ),
    path(
        "<uuid:organization_id>/",
        OrganizationDetailView.as_view(),
        name="organization-detail",
    ),
    path(
        "<uuid:organization_id>/members/",
        OrganizationMembersView.as_view(),
        name="organization-members",
    ),
    path(
        "<uuid:organization_id>/members/add/",
        OrganizationMemberCreateView.as_view(),
        name="organization-member-add",
    ),
    path(
        "members/<uuid:membership_id>/role/",
        OrganizationMemberRoleUpdateView.as_view(),
        name="organization-member-role-update",
    ),
    path(
        "members/<uuid:membership_id>/deactivate/",
        OrganizationMemberDeactivateView.as_view(),
        name="organization-member-deactivate",
    ),
    path(
        "<uuid:organization_id>/ownership/transfer/",
        OrganizationOwnershipTransferView.as_view(),
        name="organization-ownership-transfer",
    ),
]
