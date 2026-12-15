from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from core.organizations.models import Organization, OrganizationMembership
User = get_user_model()
class OrganizationAPITests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email="api-owner@example.com",
            password="TestPassword123!",
        )
        self.manager = User.objects.create_user(
            email="api-manager@example.com",
            password="TestPassword123!",
        )
        self.member = User.objects.create_user(
            email="api-member@example.com",
            password="TestPassword123!",
        )
        self.organization = Organization.objects.create(
            name="API Institute",
            slug="api-institute",
            owner=self.owner,
        )
        OrganizationMembership.objects.create(
            organization=self.organization,
            user=self.owner,
            role=OrganizationMembership.Role.ADMIN,
        )
        self.organization_url = "/api/v1/organizations/"
        self.detail_url = (
            f"{self.organization_url}{self.organization.pk}/"
        )
        self.members_url = f"{self.detail_url}members/"
    def test_anonymous_user_cannot_list_organizations(self):
        response = self.client.get(self.organization_url)
        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
    def test_authenticated_user_can_list_own_organizations(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get(self.organization_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["slug"], "api-institute")
    def test_user_cannot_see_unrelated_organization(self):
        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.organization_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
    def test_owner_can_create_organization(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.post(
            self.organization_url,
            {
                "name": "New Institute",
                "slug": "new-institute",
                "organization_type": Organization.OrganizationType.INSTITUTE,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Organization.objects.filter(slug="new-institute").exists()
        )
    def test_owner_can_view_organization_detail(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(self.organization.pk))
    def test_unrelated_user_cannot_view_organization_detail(self):
        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    def test_owner_can_list_organization_members(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get(self.members_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    def test_regular_member_cannot_list_organization_members(self):
        OrganizationMembership.objects.create(
            organization=self.organization,
            user=self.member,
            role=OrganizationMembership.Role.MEMBER,
        )
        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.members_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    def test_owner_can_add_member(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.post(
            f"{self.detail_url}members/add/",
            {
                "user_id": str(self.member.pk),
                "role": OrganizationMembership.Role.MEMBER,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            OrganizationMembership.objects.filter(
                organization=self.organization,
                user=self.member,
                is_active=True,
            ).exists()
        )
    def test_owner_can_transfer_ownership(self):
        OrganizationMembership.objects.create(
            organization=self.organization,
            user=self.member,
            role=OrganizationMembership.Role.MEMBER,
        )
        self.client.force_authenticate(user=self.owner)
        response = self.client.post(
            f"{self.detail_url}ownership/transfer/",
            {"new_owner_id": str(self.member.pk)},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.organization.refresh_from_db()
        self.assertEqual(self.organization.owner_id, self.member.pk)