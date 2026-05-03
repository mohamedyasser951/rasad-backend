"""
Management command: python manage.py seed
Creates sample Admin + Companies + Managers for development/testing.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from companies.models import Company

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with sample data for development"

    def handle(self, *args, **options):
        self.stdout.write("Seeding database...")

        # Admin
        admin, created = User.objects.get_or_create(
            email="admin@rasad.com",
            defaults={"name": "Super Admin", "role": User.Role.ADMIN,
                      "is_staff": True, "is_superuser": True},
        )
        if created:
            admin.set_password("admin123!")
            admin.save()
            self.stdout.write(self.style.SUCCESS("  [OK] Admin created: admin@rasad.com / admin123!"))
        else:
            self.stdout.write("  - Admin already exists")

        # Companies
        companies_data = [
            {"name": "Alpha Corp", "description": "First company"},
            {"name": "Beta Industries", "description": "Second company"},
            {"name": "Gamma Ltd", "description": "Third company"},
        ]
        companies = []
        for data in companies_data:
            co, created = Company.objects.get_or_create(name=data["name"],
                                                        defaults=data)
            companies.append(co)
            if created:
                self.stdout.write(self.style.SUCCESS(f"  [OK] Company: {co.name}"))

        # Managers
        managers_data = [
            {"name": "Alice Manager", "email": "alice@rasad.com", "company": companies[0]},
            {"name": "Bob Manager", "email": "bob@rasad.com", "company": companies[1]},
            {"name": "Carol Manager", "email": "carol@rasad.com", "company": companies[2]},
        ]
        for data in managers_data:
            mgr, created = User.objects.get_or_create(
                email=data["email"],
                defaults={**data, "role": User.Role.MANAGER},
            )
            if created:
                mgr.set_password("manager123!")
                mgr.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f"  [OK] Manager: {data['email']} -> {data['company'].name}"
                    )
                )

        self.stdout.write(self.style.SUCCESS("\nSeed complete!"))
        self.stdout.write("\nTest credentials:")
        self.stdout.write("  Admin:   admin@rasad.com   / admin123!")
        self.stdout.write("  Manager: alice@rasad.com   / manager123!  (Alpha Corp)")
        self.stdout.write("  Manager: bob@rasad.com     / manager123!  (Beta Industries)")
        self.stdout.write("  Manager: carol@rasad.com   / manager123!  (Gamma Ltd)")
