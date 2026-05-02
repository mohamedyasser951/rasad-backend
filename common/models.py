"""
Base model providing audit fields for all Rasad models.
"""
from django.db import models
from django.conf import settings


class TimeStampedModel(models.Model):
    """Abstract base with created_at, updated_at, created_by, soft-delete."""

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاريخ التحديث")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(app_label)s_%(class)s_set",
        verbose_name="أُنشئ بواسطة",
    )
    is_deleted = models.BooleanField(default=False, verbose_name="محذوف")

    class Meta:
        abstract = True
        ordering = ["-created_at"]

    def soft_delete(self):
        self.is_deleted = True
        self.save(update_fields=["is_deleted"])
