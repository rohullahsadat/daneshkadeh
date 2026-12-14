
import uuid

from django.conf import settings
from django.db import models


class Organization(models.Model):
    class OrganizationType(models.TextChoices):
        INSTITUTE = "institute", "Educational Institute"
        COMPANY = "company", "Company"
        SCHOOL = "school", "School"
        UNIVERSITY = "university", "University"
        OTHER = "other", "Other"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    name = models.CharField(max_length=200)

    slug = models.SlugField(
        max_length=150,
        unique=True,
    )

    organization_type = models.CharField(
        max_length=20,
        choices=OrganizationType.choices,
        default=OrganizationType.INSTITUTE,
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_organizations",
    )

    description = models.TextField(blank=True)

    website = models.URLField(blank=True)

    email = models.EmailField(blank=True)

    phone = models.CharField(max_length=30, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "organizations_organization"
        ordering = ["name"]

    def __str__(self):
        return self.name
