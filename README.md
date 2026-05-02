# الراصد – Rasad Backend API

> نظام متابعة البلاغات والأعمال اليومية للمقاولين
> **Contractor Monitoring & Daily Work Documentation System**

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | Django 5 + Django REST Framework |
| Auth | JWT via `djangorestframework-simplejwt` |
| Docs | Swagger/OpenAPI via `drf-spectacular` |
| Filtering | `django-filter` |
| CORS | `django-cors-headers` |
| Images | `Pillow` |

---

## Project Structure

```
backend/
├── core/               # Django project config (settings, root URLs, API router)
├── accounts/           # Custom User model + JWT auth (login/register/refresh/logout/me)
├── users/              # User CRUD (admin-only)
├── contractors/        # Contractor CRUD + performance metrics
├── reports/            # Field/incident reports
├── daily_work/         # Daily work documentation per contractor
├── dashboard/          # Aggregated KPI view
└── common/             # Shared: base model, permissions, pagination, utils
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env with your settings

# 3. Run migrations
python manage.py migrate

# 4. Seed demo data
python manage.py seed

# 5. Start server
python manage.py runserver
```

---

## API Reference

### Base URL
```
http://localhost:8000/api/v1/
```

### Interactive Docs
- Swagger UI: http://localhost:8000/api/docs/
- ReDoc:       http://localhost:8000/api/redoc/
- Schema:      http://localhost:8000/api/schema/

---

## Authentication

All endpoints (except login/register) require a Bearer JWT token.

```
Authorization: Bearer <access_token>
```

### Auth Endpoints

| Method | URL | Description |
|---|---|---|
| POST | `/api/v1/auth/login/` | Login → returns access + refresh tokens |
| POST | `/api/v1/auth/register/` | Create account |
| POST | `/api/v1/auth/refresh/` | Refresh access token |
| POST | `/api/v1/auth/logout/` | Blacklist refresh token |
| GET  | `/api/v1/auth/me/` | Current user profile |

**Login request:**
```json
{ "email": "admin@rasad.sa", "password": "Admin@1234" }
```

**Login response:**
```json
{
  "status": "success",
  "access": "<jwt_access_token>",
  "refresh": "<jwt_refresh_token>",
  "user": { "id": 1, "email": "...", "role": "admin", ... }
}
```

---

## Roles & Permissions

| Role | Access |
|---|---|
| `admin` | Full access to everything |
| `manager` | CRUD on contractors, reports, daily work; read users |
| `user` | Create reports/daily work, read all data |

---

## Endpoints

### Users (`/api/v1/users/`) – Admin only
```
GET    /api/v1/users/           List all users
POST   /api/v1/users/           Create user
GET    /api/v1/users/{id}/      User details
PUT    /api/v1/users/{id}/      Update user
DELETE /api/v1/users/{id}/      Delete user
POST   /api/v1/users/{id}/set_password/  Change password
```

### Contractors (`/api/v1/contractors/`) – Manager/Admin write, User read
```
GET    /api/v1/contractors/              List (filterable, searchable, paginated)
POST   /api/v1/contractors/             Create
GET    /api/v1/contractors/{id}/        Details
PUT    /api/v1/contractors/{id}/        Update
DELETE /api/v1/contractors/{id}/        Soft delete
GET    /api/v1/contractors/{id}/profile/ Profile with recent reports + daily work
```

**Filters:** `name`, `classification` (A/B/C/D), `is_active`
**Search:** `name`, `commercial_register`, `contact_person`

### Reports (`/api/v1/reports/`) – All authenticated
```
GET    /api/v1/reports/              List (filterable, searchable, paginated)
POST   /api/v1/reports/             Create (multipart/form-data for images)
GET    /api/v1/reports/{id}/        Details
PUT    /api/v1/reports/{id}/        Update
DELETE /api/v1/reports/{id}/        Soft delete
PATCH  /api/v1/reports/{id}/change_status/  Change status
```

**Filters:** `type`, `status`, `contractor`, `created_at_after`, `created_at_before`
**Search:** `report_number`, `location_name`, `observer_name`, `contractor__name`

**Report types:** `lighting` إنارة | `asphalt` أسفلت | `sidewalk` أرصفة | `other` أخرى

**Report statuses:** `new` | `in_progress` | `completed` | `violation` | `closed`

### Daily Work (`/api/v1/daily-work/`) – All authenticated
```
GET    /api/v1/daily-work/              List
POST   /api/v1/daily-work/             Create (multipart/form-data)
GET    /api/v1/daily-work/{id}/        Details
PUT    /api/v1/daily-work/{id}/        Update
DELETE /api/v1/daily-work/{id}/        Soft delete
PATCH  /api/v1/daily-work/{id}/change_status/  Change status
```

**Filters:** `contractor_id`, `status`, `work_date`, `work_date_after`, `work_date_before`
**Search:** `supervisor_name`, `activity`, `contractor__name`

### Dashboard (`/api/v1/dashboard/`) – All authenticated
```
GET /api/v1/dashboard/   KPIs + map points + status/type breakdown + at-risk contractors
```

**Response includes:**
- `kpis`: total_reports, daily_reports, active_contractors, pending_daily_work
- `status_breakdown`: count per report status
- `type_breakdown`: count per report type
- `map_points`: GPS coordinates for Leaflet map
- `at_risk_contractors`: contractors with ≥3 violations

---

## Pagination

All list endpoints are paginated. Query params:
- `page` – page number (default: 1)
- `page_size` – items per page (default: 20, max: 200)

Response envelope:
```json
{
  "count": 42,
  "next": "http://localhost:8000/api/v1/reports/?page=2",
  "previous": null,
  "results": [...]
}
```

---

## Image Upload

POST/PUT endpoints that accept images use `multipart/form-data`:

```bash
curl -X POST http://localhost:8000/api/v1/reports/ \
  -H "Authorization: Bearer <token>" \
  -F "type=lighting" \
  -F "observer_name=م. محمد" \
  -F "location_name=حي الندى" \
  -F "latitude=24.7136" \
  -F "longitude=46.6753" \
  -F "before_image=@/path/to/before.jpg" \
  -F "after_image=@/path/to/after.jpg"
```

---

## Demo Credentials (after `python manage.py seed`)

| Role | Email | Password |
|---|---|---|
| Admin | admin@rasad.sa | Admin@1234 |
| Manager | manager@rasad.sa | Manager@1234 |
| User | user@rasad.sa | User@1234 |

---

## Frontend Integration (React)

Update `VITE_API_BASE_URL` in your `.env`:
```
VITE_API_BASE_URL=http://localhost:8000
```

The existing `src/api/client.js` and `src/api/endpoints.js` already point to `/api/reports/`, `/api/contractors/`, `/api/daily-work/` — update them to the versioned paths `/api/v1/reports/` etc.

---

## Production Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Generate a strong `SECRET_KEY`
- [ ] Configure PostgreSQL (replace SQLite `DATABASE_URL`)
- [ ] Set `ALLOWED_HOSTS` to your domain
- [ ] Set `CORS_ALLOWED_ORIGINS` to your frontend domain
- [ ] Run `python manage.py collectstatic`
- [ ] Serve with Gunicorn + Nginx
- [ ] Configure media file serving (S3 or Nginx)
