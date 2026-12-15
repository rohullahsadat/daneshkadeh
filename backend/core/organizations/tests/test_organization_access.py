from django.contrib.auth import get_user_model
from django.test import TestCase
from core.organizations.models import Organization, OrganizationMembership
from core.organizations.selectors import (
    get_organization_by_id,
    get_active_organizations,
    get_user_organizations,
    get_organization_members,
    get_organization_summary,
)
from core.organizations.permissions import (
    is_organization_owner,
    is_organization_admin,
    has_organization_access,
    can_manage_organization_members,
    can_manage_organization,
)
from core.organizations.services import create_organization, add_member
User = get_user_model()
class OrganizationAccessTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email="access-owner@example.com",
            password="TestPassword123!",
        )
        self.admin = User.objects.create_user(
            email="access-admin@example.com",
            password="TestPassword123!",
        )
        self.manager = User.objects.create_user(
            email="access-manager@example.com",
            password="TestPassword123!",
        )
        self.member = User.objects.create_user(
            email="access-member@example.com",
            password="TestPassword123!",
        )
        self.outsider = User.objects.create_user(
            email="access-outsider@example.com",
            password="TestPassword123!",
        )
        self.organization = create_organization(
            name="Access Institute",
            slug="access-institute",
            owner=self.owner,
        )
        add_member(
            organization_id=self.organization.pk,
            user_id=self.admin.pk,
            role=OrganizationMembership.Role.ADMIN,
            actor=self.owner,
        )
        add_member(
            organization_id=self.organization.pk,
            user_id=self.manager.pk,
            role=OrganizationMembership.Role.MANAGER,
            actor=self.owner,
        )
        add_member(
            organization_id=self.organization.pk,
            user_id=self.member.pk,
            role=OrganizationMembership.Role.MEMBER,
            actor=self.owner,
        )
    def test_get_organization_by_id(self):
        result = get_organization_by_id(
            organization_id=self.organization.pk,
        )
        self.assertEqual(result, self.organization)
    def test_get_active_organizations(self):
        self.assertIn(
            self.organization,
            list(get_active_organizations()),
        )
    def test_get_user_organizations(self):
        self.assertIn(
            self.organization,
            list(get_user_organizations(user=self.member)),
        )
        self.assertNotIn(
            self.organization,
            list(get_user_organizations(user=self.outsider)),
        )
    def test_get_user_organizations_includes_owner(self):
        self.assertIn(
            self.organization,
            list(get_user_organizations(user=self.owner)),
        )
    def test_get_user_organizations_rejects_anonymous_user(self):
        from django.contrib.auth.models import AnonymousUser
        self.assertEqual(
            get_user_organizations(user=AnonymousUser()).count(),
            0,
        )
    def test_get_organization_members(self):
        members = get_organization_members(
            organization_id=self.organization.pk,
        )
        self.assertEqual(members.count(), 4)
    def test_get_organization_members_can_include_inactive(self):
        membership = OrganizationMembership.objects.get(
            organization=self.organization,
            user=self.member,
        )
        membership.is_active = False
        membership.save(update_fields=["is_active"])
        active_members = get_organization_members(
            organization_id=self.organization.pk,
        )
        all_members = get_organization_members(
            organization_id=self.organization.pk,
            include_inactive=True,
        )
        self.assertEqual(active_members.count(), 3)
        self.assertEqual(all_members.count(), 4)
    def test_get_organization_summary(self):
        summary = get_organization_summary(
            organization_id=self.organization.pk,
        )
        self.assertEqual(summary.active_member_count, 4)
    def test_owner_permissions(self):
        self.assertTrue(
            is_organization_owner(
                user=self.owner,
                organization=self.organization,
            )
        )
        self.assertTrue(
            is_organization_admin(
                user=self.owner,
                organization=self.organization,
            )
        )
        self.assertTrue(
            can_manage_organization(
                user=self.owner,
                organization=self.organization,
            )
        )
    def test_admin_permissions(self):
        self.assertTrue(
            is_organization_admin(
                user=self.admin,
                organization=self.organization,
            )
        )
        self.assertTrue(
            can_manage_organization_members(
                user=self.admin,
                organization=self.organization,
            )
        )
        self.assertFalse(
            can_manage_organization(
                user=self.admin,
                organization=self.organization,
            )
        )
    def test_manager_permissions(self):
        self.assertTrue(
            has_organization_access(
                user=self.manager,
                organization=self.organization,
            )
        )
        self.assertTrue(
            can_manage_organization_members(
                user=self.manager,
                organization=self.organization,
            )
        )
        self.assertFalse(
            can_manage_organization(
                user=self.manager,
                organization=self.organization,
            )
        )
    def test_regular_member_permissions(self):
        self.assertTrue(
            has_organization_access(
                user=self.member,
                organization=self.organization,
            )
        )
        self.assertFalse(
            can_manage_organization_members(
                user=self.member,
                organization=self.organization,
            )
        )
    def test_outsider_has_no_access(self):
        self.assertFalse(
            has_organization_access(
                user=self.outsider,
                organization=self.organization,
            )
        )
        self.assertFalse(
            can_manage_organization_members(
                user=self.outsider,
                organization=self.organization,
            )
        )
    def test_inactive_user_has_no_access(self):
        self.member.is_active = False
        self.member.save(update_fields=["is_active"])
        self.assertFalse(
            has_organization_access(
                user=self.member,
                organization=self.organization,
            )
        )
    def test_inactive_organization_has_no_access(self):
        self.organization.is_active = False
        self.organization.save(update_fields=["is_active"])
        self.assertFalse(
            has_organization_access(
                user=self.owner,
                organization=self.organization,
            )
        )
