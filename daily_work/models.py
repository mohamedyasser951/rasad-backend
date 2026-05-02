"""
DailyWork model – contractor's daily documentation entry.
Inferred from: DailyWorkPage.jsx form fields + mockDailyWork data.
"""
from django.db import models
from common.models import TimeStampedModel
from contractors.models import Contractor


class DailyWork(TimeStampedModel):
    STATUS_CHOICES = [
        ("pending", "قيد الانتظار"),
        ("completed", "مكتمل"),
        ("rejected", "مرفوض"),
    ]

    contractor = models.ForeignKey(
        Contractor,
        on_delete=models.CASCADE,
        related_name="dailywork",
        verbose_name="المقاول",
    )
    supervisor_name = models.CharField(max_length=150, verbose_name="اسم المشرف")
    activity = models.CharField(max_length=500, verbose_name="النشاط")
    workers_count = models.PositiveIntegerField(default=0, verbose_name="عدد العمال")
    machines_count = models.PositiveIntegerField(default=0, verbose_name="عدد الآلات")

    # Location
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="خط العرض")
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="خط الطول")
    location_name = models.CharField(max_length=255, blank=True, verbose_name="اسم الموقع")

    notes = models.TextField(blank=True, verbose_name="الملاحظات")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", verbose_name="الحالة")

    before_image = models.ImageField(upload_to="daily_work/before/", null=True, blank=True, verbose_name="صورة قبل")
    after_image = models.ImageField(upload_to="daily_work/after/", null=True, blank=True, verbose_name="صورة بعد")

    work_date = models.DateField(auto_now_add=True, verbose_name="تاريخ العمل")

    class Meta:
        verbose_name = "عمل يومي"
        verbose_name_plural = "الأعمال اليومية"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.contractor.name} – {self.work_date} – {self.supervisor_name}"
