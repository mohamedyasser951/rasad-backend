# Rasad Backend — Multi-Tenant RBAC System

A Django REST Framework backend implementing strict multi-tenant isolation with role-based access control.

## Tech Stack
- **Django 4.2** + **Django REST Framework**
- **JWT Authentication** via `djangorestframework-simplejwt`
- **SQLite** (dev) / any DB via `DATABASE_URL`
- **CORS** via `django-cors-headers`

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env with your settings

# 3. Run migrations
python manage.py migrate

# 4. Seed sample data (dev only)
python manage.py seed

# 5. Start server
python manage.py runserver
```

## Test Credentials (after seed)
| Role    | Email              | Password     | Company          |
|---------|--------------------|--------------|------------------|
| Admin   | admin@rasad.com    | admin123!    | (all companies)  |
| Manager | alice@rasad.com    | manager123!  | Alpha Corp       |
| Manager | bob@rasad.com      | manager123!  | Beta Industries  |
| Manager | carol@rasad.com    | manager123!  | Gamma Ltd        |

## API Reference

### Authentication
| Method | URL | Description | Auth Required |
|--------|-----|-------------|---------------|
| POST | `/api/auth/login/` | Login → returns JWT tokens | No |
| POST | `/api/auth/logout/` | Blacklist refresh token | Yes |
| POST | `/api/auth/refresh/` | Refresh access token | Yes |
| GET  | `/api/auth/me/` | Current user profile | Yes |
| POST | `/api/auth/change-password/` | Change password | Yes |

### Admin: Manager Management
| Method | URL | Description | Role |
|--------|-----|-------------|------|
| GET    | `/api/auth/managers/` | List all managers | Admin |
| POST   | `/api/auth/managers/` | Create manager | Admin |
| GET    | `/api/auth/managers/<id>/` | Get manager detail | Admin |
| PATCH  | `/api/auth/managers/<id>/` | Update manager | Admin |
| DELETE | `/api/auth/managers/<id>/` | Delete manager | Admin |
| PATCH  | `/api/auth/managers/<id>/assign-company/` | Assign to company | Admin |

### Companies
| Method | URL | Description | Role |
|--------|-----|-------------|------|
| GET    | `/api/companies/` | All companies (Admin) / Own company (Manager) | Both |
| POST   | `/api/companies/` | Create company | Admin |
| GET    | `/api/companies/<id>/` | Company detail | Both* |
| PATCH  | `/api/companies/<id>/` | Update company | Admin |
| DELETE | `/api/companies/<id>/` | Deactivate company | Admin |
| GET    | `/api/companies/<id>/dashboard/` | Company stats | Both* |

*Manager is restricted to their own company_id — attempting to access another company returns **403 Forbidden**.

## Security Architecture

### Multi-Tenant Isolation
The `CompanyFilterMixin` and `CompanyQuerysetMixin` enforce isolation at two levels:
1. **Queryset level** — Managers only ever query rows belonging to their company
2. **Object level** — Even direct ID access is blocked if `company_id` doesn't match

```python
# Example: Manager tries to access /api/companies/99/ (not their company)
# → 403 Forbidden: "Access denied. You can only access your own company's data."
```

### JWT Token Payload
```json
{
  "user_id": 1,
  "name": "Alice Manager",
  "email": "alice@rasad.com",
  "role": "manager",
  "company_id": 1
}
```

### Running Tests
```bash
python manage.py test --verbosity=2
```
15 tests covering auth, admin permissions, and manager isolation.
