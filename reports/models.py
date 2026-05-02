"""
Report model – field incident / maintenance reports.
Inferred from: ReportsPage.jsx form fields, mockReports data.
"""
from django.db import models
from common.models import TimeStampedModel
from contractors.models import Contractor


class Report(TimeStampedModel):
    REPORT_TYPE_CHOICES = [
        ("lighting", "إنارة"),
        ("asphalt", "أسفلت"),
        ("sidewalk", "رصيف"),
        ("other", "أخرى"),
    ]

    STATUS_CHOICES = [
        ("new", "جديد"),
        ("in_progress", "قيد التنفيذ"),
        ("completed", "مكتمل"),
        ("violation", "مخالفة"),
        ("closed", "مغلق"),
    ]

    report_number = models.CharField(max_length=50, unique=True, verbose_name="رقم البلاغ")
    type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES, verbose_name="نوع البلاغ")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new", verbose_name="الحالة")

    # Location
    location_name = models.CharField(max_length=255, blank=True, verbose_name="اسم الموقع")
    latitude = models.DecimalField(max_digits=18, decimal_places=9, null=True, blank=True, verbose_name="خط العرض")
    longitude = models.DecimalField(max_digits=18, decimal_places=9, null=True, blank=True, verbose_name="خط الطول")


    # People
    observer_name = models.CharField(max_length=150, verbose_name="اسم المراقب")
    contractor = models.ForeignKey(
        Contractor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="المقاول",
    )

    # Content
    notes = models.TextField(blank=True, verbose_name="الملاحظات")
    before_image = models.ImageField(upload_to="reports/before/", null=True, blank=True, verbose_name="صورة قبل")
    after_image = models.ImageField(upload_to="reports/after/", null=True, blank=True, verbose_name="صورة بعد")

    class Meta:
        verbose_name = "بلاغ"
        verbose_name_plural = "البلاغات"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.report_number} – {self.get_type_display()}"

    def save(self, *args, **kwargs):
        if not self.report_number:
            last = Report.objects.order_by("-id").first()
            next_num = (last.id + 1) if last else 1001
            self.report_number = f"R-{next_num}"
        super().save(*args, **kwargs)
