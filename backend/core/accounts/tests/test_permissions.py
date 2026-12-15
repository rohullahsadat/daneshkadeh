
from datetime import timedelta

from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase
from django.utils import timezone

from core.accounts.models import (
    Permission,
    Role,
    User,
    UserRole,
)
from core.accounts.permissions.checks import (
    has_all_permissions,
    has_any_permission,
    has_permission,
)
from core.accounts.services.permission_service import (
    grant_permission_to_role,
    revoke_permission_from_role,
)
from core.accounts.services.protection_service import (
    deactivate_permission,
    deactivate_role,
)
from core.accounts.services.role_service import grant_role, revoke_role


class PermissionServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="student@example.com",
            password="StrongPassword123!",
        )

        self.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="StrongPassword123!",
        )

        self.role = Role.objects.create(
            code="student",
            name="Student",
            is_system=True,
        )

        self.permission = Permission.objects.create(
            module="courses",
            action="view",
            name="View courses",
            is_system=True,
        )

        self.assignment = grant_role(
            user=self.user,
            role_code="student",
            granted_by=self.admin,
        )

        grant_permission_to_role(
            role_id=self.role.pk,
            permission_id=self.permission.pk,
            granted_by=self.admin,
        )

        # The role must be assigned to the user.
        self.assignment.role = self.role
        self.assignment.save(update_fields=["role"])

    def test_user_has_assigned_permission(self):
        self.assertTrue(
            has_permission(self.user, "courses.view")
        )

    def test_anonymous_user_has_no_permission(self):
        self.assertFalse(
            has_permission(AnonymousUser(), "courses.view")
        )

    def test_inactive_user_has_no_permission(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        self.assertFalse(
            has_permission(self.user, "courses.view")
        )
        
    def test_superuser_rejects_invalid_permission_code(self):

    
        self.assertTrue(
            has_permission(self.admin, "any_module.any_action")
        )

    def test_revoked_role_removes_permission(self):
        revoke_role(
            assignment_id=self.assignment.pk,
            revoked_by=self.admin,
        )

        self.assertFalse(
            has_permission(self.user, "courses.view")
        )

    def test_expired_role_removes_permission(self):
        now = timezone.now()

        self.assignment.granted_at = now - timedelta(days=2)
        self.assignment.expires_at = now - timedelta(days=1)

        self.assignment.save(
            update_fields=["granted_at", "expires_at"]
        )

        self.assertFalse(
            has_permission(self.user, "courses.view")
        )

    def test_inactive_role_removes_permission(self):
        self.role.is_active = False
        self.role.save(update_fields=["is_active"])

        self.assertFalse(
            has_permission(self.user, "courses.view")
        )

    def test_inactive_permission_removes_access(self):
        self.permission.is_active = False
        self.permission.save(update_fields=["is_active"])

        self.assertFalse(
            has_permission(self.user, "courses.view")
        )

    def test_invalid_permission_code_returns_false(self):
        self.assertFalse(
            has_permission(self.user, "courses")
        )

        self.assertFalse(
            has_permission(self.user, "courses.view.edit")
        )

    def test_permission_code_with_uppercase_is_rejected(self):
        self.assertFalse(
            has_permission(self.user, "Courses.view")
        )
    def test_permission_code_with_invalid_characters_is_rejected(self):
        self.assertFalse(
            has_permission(self.user, "courses.view-all")
        )
        self.assertFalse(
            has_permission(self.user, "courses view")
        )
    def test_non_string_permission_code_is_rejected(self):
        self.assertFalse(has_permission(self.user, None))
        self.assertFalse(has_permission(self.user, 123))
    def test_permission_list_with_invalid_code(self):
        self.assertFalse(
            has_all_permissions(
                self.user,
                ["courses.view", None],
            )
        )
        self.assertTrue(
            has_any_permission(
                self.user,
                ["courses.view", None],
            )
        )
    def test_has_all_permissions(self):
        self.assertTrue(
            has_all_permissions(
                self.user,
                ["courses.view"],
            )
        )

        self.assertFalse(
            has_all_permissions(
                self.user,
                ["courses.view", "courses.create"],
            )
        )

    def test_has_any_permission(self):
        self.assertTrue(
            has_any_permission(
                self.user,
                ["courses.view", "courses.create"],
            )
        )

        self.assertFalse(
            has_any_permission(
                self.user,
                ["courses.delete", "courses.publish"],
            )
        )

    def test_empty_permission_lists_return_false(self):
        self.assertFalse(
            has_all_permissions(self.user, [])
        )

        self.assertFalse(
            has_any_permission(self.user, [])
        )

    def test_duplicate_permission_assignment_is_rejected(self):
        with self.assertRaises(ValidationError):
            grant_permission_to_role(
                role_id=self.role.pk,
                permission_id=self.permission.pk,
                granted_by=self.admin,
            )

    def test_revoke_permission_from_role(self):
        result = revoke_permission_from_role(
            role_id=self.role.pk,
            permission_id=self.permission.pk,
        )

        self.assertTrue(result)
        self.assertFalse(
            has_permission(self.user, "courses.view")
        )

    def test_inactive_role_cannot_receive_permission(self):
        another_role = Role.objects.create(
            code="temporary",
            name="Temporary",
            is_active=False,
        )

        with self.assertRaises(ValidationError):
            grant_permission_to_role(
                role_id=another_role.pk,
                permission_id=self.permission.pk,
            )

    def test_inactive_permission_cannot_be_assigned(self):
        another_permission = Permission.objects.create(
            module="courses",
            action="edit",
            name="Edit courses",
            is_active=False,
        )

        with self.assertRaises(ValidationError):
            grant_permission_to_role(
                role_id=self.role.pk,
                permission_id=another_permission.pk,
            )


class ProtectionServiceTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="StrongPassword123!",
        )

        self.normal_user = User.objects.create_user(
            email="user@example.com",
            password="StrongPassword123!",
        )

        self.role = Role.objects.create(
            code="temporary",
            name="Temporary",
            is_system=False,
        )

        self.permission = Permission.objects.create(
            module="courses",
            action="edit",
            name="Edit courses",
            is_system=False,
        )

    def test_superuser_can_deactivate_regular_role(self):
        result = deactivate_role(
            role_id=self.role.pk,
            actor=self.admin,
        )

        self.assertFalse(result.is_active)

    def test_superuser_cannot_deactivate_system_role(self):
        self.role.is_system = True
        self.role.save(update_fields=["is_system"])

        with self.assertRaises(ValidationError):
            deactivate_role(
                role_id=self.role.pk,
                actor=self.admin,
            )

    def test_normal_user_cannot_deactivate_role(self):
        with self.assertRaises(PermissionDenied):
            deactivate_role(
                role_id=self.role.pk,
                actor=self.normal_user,
            )

    def test_superuser_can_deactivate_regular_permission(self):
        result = deactivate_permission(
            permission_id=self.permission.pk,
            actor=self.admin,
        )

        self.assertFalse(result.is_active)

    def test_superuser_cannot_deactivate_system_permission(self):
        self.permission.is_system = True
        self.permission.save(update_fields=["is_system"])

        with self.assertRaises(ValidationError):
            deactivate_permission(
                permission_id=self.permission.pk,
                actor=self.admin,
            )
            
    
        self.assertFalse(
            has_permission(self.admin, "Courses.view")
        )

        self.assertFalse(
            has_permission(self.admin, "invalid-code.view")
        )

        self.assertFalse(
            has_permission(self.admin, None)
        )

    def test_normal_user_cannot_deactivate_permission(self):
        with self.assertRaises(PermissionDenied):
            deactivate_permission(
                permission_id=self.permission.pk,
                actor=self.normal_user,
            )
