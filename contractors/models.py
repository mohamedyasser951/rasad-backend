"""
Contractor model – represents a contracting company monitored by Rasad.
"""
from django.db import models
from django.conf import settings
from common.models import TimeStampedModel


class Contractor(TimeStampedModel):
    name = models.CharField(max_length=255, verbose_name="اسم الشركة")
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
    def projects_count(self):
        return getattr(self, "_projects_count", 0)
