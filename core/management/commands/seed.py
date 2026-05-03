"""
Management command: python manage.py seed
Creates demo users, contractors, reports, and daily work entries.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from contractors.models import Contractor
from reports.models import Report
from daily_work.models import DailyWork

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with demo data for Rasad"

    def handle(self, *args, **kwargs):
        self.stdout.write("🌱 Seeding Rasad demo data...")

        # Users
        admin = User.objects.create_superuser(
            email="admin@rasad.sa",
            password="Admin@1234",
            name="مدير النظام",
            role="admin",
        ) if not User.objects.filter(email="admin@rasad.sa").exists() else User.objects.get(email="admin@rasad.sa")

        manager, _ = User.objects.get_or_create(
            email="manager@rasad.sa",
            defaults=dict(name="م. خالد المدير", role="manager"),
        )
        manager.set_password("Manager@1234")
        manager.save()

        user, _ = User.objects.get_or_create(
            email="user@rasad.sa",
            defaults=dict(name="م. محمد ياسر", role="manager"), # Seeding as manager to satisfy validation
        )
        user.set_password("User@1234")
        user.save()

        # Contractors
        c1, _ = Contractor.objects.get_or_create(name="شركة العنزي للمقاولات", defaults={"created_by": admin})
        c2, _ = Contractor.objects.get_or_create(name="شركة اليمامة للمقاولات", defaults={"created_by": admin})
        c3, _ = Contractor.objects.get_or_create(name="شركة الفوزان للمقاولات", defaults={"created_by": admin})

        # Assign first contractor to manager
        manager.role = "supervisor"
        manager.contractor = c1
        manager.save()

        # Reports
        for data in [
            dict(type="lighting", status="in_progress", location_name="حي الندى", latitude=24.7136, longitude=46.6753, observer_name="م. محمد ياسر", contractor=c1, notes="عطل في أعمدة الإنارة"),
            dict(type="asphalt", status="new", location_name="حي الواحة", latitude=24.7082, longitude=46.6679, observer_name="م. محمد ياسر", contractor=c2, notes="تصدعات في الطبقة الأسفلتية"),
            dict(type="sidewalk", status="completed", location_name="حي النرجس", latitude=24.7200, longitude=46.6900, observer_name="م. خالد المدير", contractor=c3, notes="إصلاح الأرصفة"),
        ]:
            if not Report.objects.filter(location_name=data["location_name"], type=data["type"]).exists():
                Report.objects.create(created_by=admin, **data)

        # Daily Work
        for data in [
            dict(contractor=c1, supervisor_name="م. خالد السبيعي", activity="صيانة إنارة", workers_count=8, machines_count=2, latitude=24.7112, longitude=46.6622, status="completed"),
            dict(contractor=c2, supervisor_name="م. سارة القحطاني", activity="سفلتة طريق", workers_count=12, machines_count=4, latitude=24.7047, longitude=46.6841, status="pending"),
        ]:
            if not DailyWork.objects.filter(contractor=data["contractor"], supervisor_name=data["supervisor_name"]).exists():
                DailyWork.objects.create(created_by=admin, **data)

        self.stdout.write(self.style.SUCCESS("✅ Demo data seeded successfully!"))
        self.stdout.write("\nDemo credentials:")
        self.stdout.write("  Admin:   admin@rasad.sa / Admin@1234")
        self.stdout.write("  Manager: manager@rasad.sa / Manager@1234")
        self.stdout.write("  User:    user@rasad.sa / User@1234")
