"""
Contractor model – represents a contracting company monitored by Rasad.
"""
from django.db import models
from common.models import TimeStampedModel


class Contractor(TimeStampedModel):
    CLASSIFICATION_CHOICES = [
        ("A", "تصنيف أ"),
        ("B", "تصنيف ب"),
        ("C", "تصنيف ج"),
        ("D", "تصنيف د"),
    ]

    name = models.CharField(max_length=255, verbose_name="اسم الشركة")
    classification = models.CharField(
        max_length=1, choices=CLASSIFICATION_CHOICES, default="C", verbose_name="التصنيف"
    )
    commercial_register = models.CharField(
        max_length=50, blank=True, verbose_name="السجل التجاري"
    )
    contact_person = models.CharField(max_length=150, blank=True, verbose_name="مسؤول التواصل")
    phone = models.CharField(max_length=20, blank=True, verbose_name="رقم الهاتف")
    email = models.EmailField(blank=True, verbose_name="البريد الإلكتروني")
    is_active = models.BooleanField(default=True, verbose_name="نشط")

    class Meta:
        verbose_name = "مقاول"
        verbose_name_plural = "المقاولون"
        ordering = ["name"]

    def __str__(self):
        return self.name

    # ── computed metrics (annotated by the viewset) ──
    @property
    def violations_count(self):
        return getattr(self, "_violations_count", 0)

    @property
    def projects_count(self):
        return getattr(self, "_projects_count", 0)
