
import uuid

from django.db import models
from django.db.models import Q


class Category(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        related_name="children",
        null=True,
        blank=True,
    )

    is_active = models.BooleanField(
        default=True,
        db_index=True,
    )

    sort_order = models.PositiveIntegerField(
        default=0,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "courses_category"
        ordering = ["sort_order", "created_at"]
        verbose_name = "Category"
        verbose_name_plural = "Categories"

        constraints = [
            models.CheckConstraint(
                condition=~Q(id=models.F("parent_id")),
                name="courses_category_not_own_parent",
            ),
        ]

        indexes = [
            models.Index(
                fields=["parent", "is_active", "sort_order"],
                name="courses_category_tree_idx",
            ),
        ]

    def __str__(self):
        return str(self.id)
