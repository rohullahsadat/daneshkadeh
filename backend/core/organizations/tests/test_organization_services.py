from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from core.organizations.models import Organization, OrganizationMembership
from core.organizations.services import (
    create_organization,
    add_member,
    change_member_role,
    deactivate_member,
    transfer_organization_ownership,
)
User = get_user_model()
class OrganizationServiceTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email="owner@example.com",
            password="TestPassword123!",
        )
        self.manager = User.objects.create_user(
            email="manager@example.com",
            password="TestPassword123!",
        )
        self.member = User.objects.create_user(
            email="member@example.com",
            password="TestPassword123!",
        )
        self.new_owner = User.objects.create_user(
            email="newowner@example.com",
            password="TestPassword123!",
        )
        self.organization = create_organization(
            name="Test Institute",
            slug="test-institute",
            owner=self.owner,
        )
    def test_create_organization_adds_owner_as_admin(self):
        membership = OrganizationMembership.objects.get(
            organization=self.organization,
            user=self.owner,
        )
        self.assertEqual(membership.role, OrganizationMembership.Role.ADMIN)
        self.assertTrue(membership.is_active)
    def test_create_organization_rejects_inactive_owner(self):
        self.member.is_active = False
        self.member.save(update_fields=["is_active"])
        with self.assertRaises(ValidationError):
            create_organization(
                name="Inactive Institute",
                slug="inactive-institute",
                owner=self.member,
            )
    def test_add_member(self):
        membership = add_member(
            organization_id=self.organization.pk,
            user_id=self.member.pk,
            role=OrganizationMembership.Role.MEMBER,
            actor=self.owner,
        )
        self.assertEqual(membership.user, self.member)
        self.assertTrue(membership.is_active)
    def test_manager_can_add_member(self):
        add_member(
            organization_id=self.organization.pk,
            user_id=self.manager.pk,
            role=OrganizationMembership.Role.MANAGER,
            actor=self.owner,
        )
        membership = add_member(
            organization_id=self.organization.pk,
            user_id=self.member.pk,
            role=OrganizationMembership.Role.MEMBER,
            actor=self.manager,
        )
        self.assertTrue(membership.is_active)
    def test_manager_cannot_appoint_admin(self):
        add_member(
            organization_id=self.organization.pk,
            user_id=self.manager.pk,
            role=OrganizationMembership.Role.MANAGER,
            actor=self.owner,
        )
        with self.assertRaises(ValidationError):
            add_member(
                organization_id=self.organization.pk,
                user_id=self.member.pk,
                role=OrganizationMembership.Role.ADMIN,
                actor=self.manager,
            )
    def test_duplicate_active_membership_is_rejected(self):
        add_member(
            organization_id=self.organization.pk,
            user_id=self.member.pk,
            role=OrganizationMembership.Role.MEMBER,
            actor=self.owner,
        )
        with self.assertRaises(ValidationError):
            add_member(
                organization_id=self.organization.pk,
                user_id=self.member.pk,
                role=OrganizationMembership.Role.MEMBER,
                actor=self.owner,
            )
    def test_inactive_membership_can_be_reactivated(self):
        membership = OrganizationMembership.objects.create(
            organization=self.organization,
            user=self.member,
            role=OrganizationMembership.Role.MEMBER,
            is_active=False,
        )
        reactivated = add_member(
            organization_id=self.organization.pk,
            user_id=self.member.pk,
            role=OrganizationMembership.Role.INSTRUCTOR,
            actor=self.owner,
        )
        membership.refresh_from_db()
        self.assertEqual(reactivated.pk, membership.pk)
        self.assertTrue(membership.is_active)
        self.assertEqual(
            membership.role,
            OrganizationMembership.Role.INSTRUCTOR,
        )
    def test_change_member_role(self):
        membership = add_member(
            organization_id=self.organization.pk,
            user_id=self.member.pk,
            role=OrganizationMembership.Role.MEMBER,
            actor=self.owner,
        )
        updated = change_member_role(
            membership_id=membership.pk,
            role=OrganizationMembership.Role.INSTRUCTOR,
            actor=self.owner,
        )
        self.assertEqual(
            updated.role,
            OrganizationMembership.Role.INSTRUCTOR,
        )
    def test_manager_cannot_change_admin_role(self):
        manager_membership = add_member(
            organization_id=self.organization.pk,
            user_id=self.manager.pk,
            role=OrganizationMembership.Role.MANAGER,
            actor=self.owner,
        )
        admin_membership = add_member(
            organization_id=self.organization.pk,
            user_id=self.new_owner.pk,
            role=OrganizationMembership.Role.ADMIN,
            actor=self.owner,
        )
        with self.assertRaises(ValidationError):
            change_member_role(
                membership_id=admin_membership.pk,
                role=OrganizationMembership.Role.MEMBER,
                actor=self.manager,
            )
    def test_owner_role_cannot_be_changed(self):
        owner_membership = OrganizationMembership.objects.get(
            organization=self.organization,
            user=self.owner,
        )
        with self.assertRaises(ValidationError):
            change_member_role(
                membership_id=owner_membership.pk,
                role=OrganizationMembership.Role.MEMBER,
                actor=self.owner,
            )
    def test_deactivate_member(self):
        membership = add_member(
            organization_id=self.organization.pk,
            user_id=self.member.pk,
            role=OrganizationMembership.Role.MEMBER,
            actor=self.owner,
        )
        deactivated = deactivate_member(
            membership_id=membership.pk,
            actor=self.owner,
        )
        self.assertFalse(deactivated.is_active)
    def test_manager_can_deactivate_regular_member(self):
        add_member(
            organization_id=self.organization.pk,
            user_id=self.manager.pk,
            role=OrganizationMembership.Role.MANAGER,
            actor=self.owner,
        )
        membership = add_member(
            organization_id=self.organization.pk,
            user_id=self.member.pk,
            role=OrganizationMembership.Role.MEMBER,
            actor=self.manager,
        )
        deactivated = deactivate_member(
            membership_id=membership.pk,
            actor=self.manager,
        )
        self.assertFalse(deactivated.is_active)
    def test_owner_cannot_be_deactivated(self):
        owner_membership = OrganizationMembership.objects.get(
            organization=self.organization,
            user=self.owner,
        )
        with self.assertRaises(ValidationError):
            deactivate_member(
                membership_id=owner_membership.pk,
                actor=self.owner,
            )
    def test_manager_cannot_deactivate_admin(self):
        add_member(
            organization_id=self.organization.pk,
            user_id=self.manager.pk,
            role=OrganizationMembership.Role.MANAGER,
            actor=self.owner,
        )
        admin_membership = add_member(
            organization_id=self.organization.pk,
            user_id=self.new_owner.pk,
            role=OrganizationMembership.Role.ADMIN,
            actor=self.owner,
        )
        with self.assertRaises(ValidationError):
            deactivate_member(
                membership_id=admin_membership.pk,
                actor=self.manager,
            )
    def test_transfer_ownership(self):
        add_member(
            organization_id=self.organization.pk,
            user_id=self.new_owner.pk,
            role=OrganizationMembership.Role.MEMBER,
            actor=self.owner,
        )
        transferred = transfer_organization_ownership(
            organization_id=self.organization.pk,
            new_owner_id=self.new_owner.pk,
            actor=self.owner,
        )
        self.assertEqual(transferred.owner_id, self.new_owner.pk)
        old_owner_membership = OrganizationMembership.objects.get(
            organization=self.organization,
            user=self.owner,
        )
        new_owner_membership = OrganizationMembership.objects.get(
            organization=self.organization,
            user=self.new_owner,
        )
        self.assertEqual(
            old_owner_membership.role,
            OrganizationMembership.Role.ADMIN,
        )
        self.assertEqual(
            new_owner_membership.role,
            OrganizationMembership.Role.ADMIN,
        )
    def test_non_owner_cannot_transfer_ownership(self):
        add_member(
            organization_id=self.organization.pk,
            user_id=self.manager.pk,
            role=OrganizationMembership.Role.MANAGER,
            actor=self.owner,
        )
        with self.assertRaises(ValidationError):
            transfer_organization_ownership(
                organization_id=self.organization.pk,
                new_owner_id=self.new_owner.pk,
                actor=self.manager,
            )
    def test_new_owner_must_be_active_member(self):
        with self.assertRaises(ValidationError):
            transfer_organization_ownership(
                organization_id=self.organization.pk,
                new_owner_id=self.new_owner.pk,
                actor=self.owner,
            )
