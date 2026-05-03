"""
Automated tests for multi-tenant RBAC security.
Run: python manage.py test
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from companies.models import Company

User = get_user_model()


class BaseTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.company_a = Company.objects.create(name="Company A")
        self.company_b = Company.objects.create(name="Company B")

        self.admin = User.objects.create_user(
            email="admin@test.com", password="adminpass",
            name="Admin", role=User.Role.ADMIN
        )
        self.manager_a = User.objects.create_user(
            email="manager_a@test.com", password="managerpass",
            name="Manager A", role=User.Role.MANAGER, company=self.company_a
        )
        self.manager_b = User.objects.create_user(
            email="manager_b@test.com", password="managerpass",
            name="Manager B", role=User.Role.MANAGER, company=self.company_b
        )

    def login(self, email, password):
        response = self.client.post(
            "/api/auth/login/",
            {"email": email, "password": password},
            format="json",
        )
        token = response.data.get("access")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        return response


class AuthTests(BaseTestCase):
    def test_login_success(self):
        r = self.login("admin@test.com", "adminpass")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertIn("access", r.data)
        self.assertEqual(r.data["user"]["role"], "admin")

    def test_login_wrong_password(self):
        r = self.client.post(
            "/api/auth/login/",
            {"email": "admin@test.com", "password": "wrong"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_endpoint(self):
        self.login("manager_a@test.com", "managerpass")
        r = self.client.get("/api/auth/me/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["email"], "manager_a@test.com")
        self.assertEqual(r.data["company"], self.company_a.id)


class AdminPermissionTests(BaseTestCase):
    def test_admin_can_list_all_companies(self):
        self.login("admin@test.com", "adminpass")
        r = self.client.get("/api/companies/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["count"], 2)

    def test_admin_can_create_company(self):
        self.login("admin@test.com", "adminpass")
        r = self.client.post("/api/companies/", {"name": "New Co"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_admin_can_list_managers(self):
        self.login("admin@test.com", "adminpass")
        r = self.client.get("/api/auth/managers/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["count"], 2)

    def test_admin_can_create_manager(self):
        self.login("admin@test.com", "adminpass")
        r = self.client.post("/api/auth/managers/", {
            "name": "New Manager",
            "email": "new@test.com",
            "password": "newpass123!",
            "password_confirm": "newpass123!",
            "company": self.company_a.id,
        }, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_admin_can_delete_manager(self):
        self.login("admin@test.com", "adminpass")
        r = self.client.delete(f"/api/auth/managers/{self.manager_a.id}/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)


class ManagerIsolationTests(BaseTestCase):
    def test_manager_sees_only_own_company(self):
        """CRITICAL: Manager A must NOT see Company B."""
        self.login("manager_a@test.com", "managerpass")
        r = self.client.get("/api/companies/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["count"], 1)
        self.assertEqual(r.data["results"][0]["id"], self.company_a.id)

    def test_manager_cannot_access_other_company(self):
        """CRITICAL: Manager A must get 403 when accessing Company B."""
        self.login("manager_a@test.com", "managerpass")
        r = self.client.get(f"/api/companies/{self.company_b.id}/")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_manager_can_access_own_company(self):
        self.login("manager_a@test.com", "managerpass")
        r = self.client.get(f"/api/companies/{self.company_a.id}/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_manager_cannot_create_company(self):
        """Managers cannot create companies."""
        self.login("manager_a@test.com", "managerpass")
        r = self.client.post("/api/companies/", {"name": "Hacked Co"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_manager_cannot_list_managers(self):
        """Managers cannot access the admin manager management endpoints."""
        self.login("manager_a@test.com", "managerpass")
        r = self.client.get("/api/auth/managers/")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_manager_cannot_delete_company(self):
        self.login("manager_a@test.com", "managerpass")
        r = self.client.delete(f"/api/companies/{self.company_a.id}/")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_access_denied(self):
        r = self.client.get("/api/companies/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)
