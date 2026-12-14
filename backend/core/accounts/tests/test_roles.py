from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from core.accounts.models import Role, User, UserRole
from core.accounts.services.role_service import grant_role, revoke_role


class RoleServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="student@example.com",
            password="StrongPassword123!",
        )

        self.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="StrongPassword123!",
        )

        self.student_role = Role.objects.create(
            code="student",
            name="Student",
            is_system=True,
        )

        self.instructor_role = Role.objects.create(
            code="instructor",
            name="Instructor",
            is_system=True,
        )

    def test_grant_role(self):
        assignment = grant_role(
            user=self.user,
            role_code="student",
            granted_by=self.admin,
        )

        self.assertEqual(assignment.user, self.user)
        self.assertEqual(assignment.role, self.student_role)
        self.assertTrue(assignment.is_effective)

    def test_user_can_have_multiple_roles(self):
        grant_role(
            user=self.user,
            role_code="student",
            granted_by=self.admin,
        )

        grant_role(
            user=self.user,
            role_code="instructor",
            granted_by=self.admin,
        )

        self.assertEqual(
            UserRole.objects.filter(
                user=self.user,
                revoked_at__isnull=True,
            ).count(),
            2,
        )

    def test_duplicate_active_role_is_rejected(self):
        grant_role(
            user=self.user,
            role_code="student",
            granted_by=self.admin,
        )

        with self.assertRaises(ValidationError):
            grant_role(
                user=self.user,
                role_code="student",
                granted_by=self.admin,
            )

    def test_inactive_user_cannot_receive_role(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        with self.assertRaises(ValidationError):
            grant_role(
                user=self.user,
                role_code="student",
                granted_by=self.admin,
            )

    def test_inactive_role_cannot_be_assigned(self):
        self.student_role.is_active = False
        self.student_role.save(update_fields=["is_active"])

        with self.assertRaises(ValidationError):
            grant_role(
                user=self.user,
                role_code="student",
                granted_by=self.admin,
            )

    def test_expired_role_is_closed_before_reassignment(self):
        assignment = grant_role(
            user=self.user,
            role_code="student",
            granted_by=self.admin,
            expires_at=timezone.now() + timedelta(days=1),
        )

        now = timezone.now()

        assignment.granted_at = now - timedelta(minutes=2)
        assignment.expires_at = now - timedelta(minutes=1)

        assignment.save(
            update_fields=["granted_at", "expires_at"]
        )

        new_assignment = grant_role(
            user=self.user,
            role_code="student",
            granted_by=self.admin,
        )

        assignment.refresh_from_db()

        self.assertIsNotNone(assignment.revoked_at)
        self.assertEqual(new_assignment.user, self.user)
        self.assertNotEqual(assignment.pk, new_assignment.pk)

    def test_revoke_role(self):
        assignment = grant_role(
            user=self.user,
            role_code="student",
            granted_by=self.admin,
        )

        revoked = revoke_role(
            assignment_id=assignment.pk,
            revoked_by=self.admin,
            reason="Test revocation",
        )

        self.assertIsNotNone(revoked.revoked_at)
        self.assertEqual(revoked.revoked_by, self.admin)
        self.assertEqual(revoked.revocation_reason, "Test revocation")
        self.assertFalse(revoked.is_effective)

    def test_revoked_role_can_be_assigned_again(self):
        assignment = grant_role(
            user=self.user,
            role_code="student",
            granted_by=self.admin,
        )

        revoke_role(
            assignment_id=assignment.pk,
            revoked_by=self.admin,
            reason="Test",
        )

        new_assignment = grant_role(
            user=self.user,
            role_code="student",
            granted_by=self.admin,
        )

        self.assertNotEqual(assignment.pk, new_assignment.pk)

    def test_cannot_revoke_role_twice(self):
        assignment = grant_role(
            user=self.user,
            role_code="student",
            granted_by=self.admin,
        )

        revoke_role(
            assignment_id=assignment.pk,
            revoked_by=self.admin,
        )

        with self.assertRaises(ValidationError):
            revoke_role(
                assignment_id=assignment.pk,
                revoked_by=self.admin,
            )