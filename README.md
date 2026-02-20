# Real Estate Lead Management CRM

A production-style CRM backend (Django REST Framework + PostgreSQL) with a React + Vite frontend.  
Supports public lead capture, internal CRM workflows, role-based access, analytics, and audit logging.

---

**Tech Stack**
- Backend: Django 6 + DRF + PostgreSQL
- Auth: JWT (access + refresh)
- Frontend: React + Vite

---

**Project Structure**
- `realestate-crm/` — Django backend
- `frontend/` — React frontend

---

## Features

**Public Lead Capture**
- Anyone can submit leads (no login)
- Auto-assigns to least-loaded agent
- Endpoint: `POST /api/public/lead/`

**Internal CRM (JWT Protected)**
- Agents see only their own leads
- Admins see all leads
- Lead lifecycle: `NEW → CONTACTED → QUALIFIED → CLOSED`
- Admin can reassign leads
- Dashboard analytics
- Pagination + filtering
- Activity logs (audit trail)

---

## Architecture & Flow

**High-Level Architecture**
```
Public Users
   |
   v
Public Lead Form (React)
   |
   v
POST /api/public/lead/
   |
   v
Django REST API (Leads App)
   |
   v
PostgreSQL
   |
   v
Internal CRM (React + JWT)
   |
   v
Agents / Admins
```

**Request Flow (Public Lead)**
1. User submits public form (no auth)
2. `POST /api/public/lead/`
3. Lead saved with `status=NEW`
4. Auto-assigned to least-loaded agent
5. ActivityLog created

**Request Flow (Internal CRM)**
1. User logs in ? receives JWT access token
2. Client calls protected APIs with `Authorization: Bearer <token>`
3. Agents see only assigned leads
4. Admins see all leads and can reassign

---


## Quick Start

### 1) Backend (Django)

```powershell
cd C:\Users\Admin\Desktop\projet\CRM\realestate-crm
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### 2) Frontend (React + Vite)

```powershell
cd C:\Users\Admin\Desktop\projet\CRM\frontend
npm install
npm run dev
```

Frontend runs at: `http://localhost:5173`

---

## Environment Variables

Backend `.env` (example):
```
DEBUG=True
SECRET_KEY=your-secret
ALLOWED_HOSTS=localhost,127.0.0.1

DB_HOST=localhost
DB_NAME=realestate-db
DB_USER=postgres
DB_PASSWORD=root
DB_PORT=5432
```

Frontend `.env`:
```
VITE_API_BASE=http://127.0.0.1:8000/api
```

---

## Public vs Internal Flow

**Public Lead Form**
- UI: `http://localhost:5173/public`
- API: `POST /api/public/lead/`
- Fields: `name`, `phone`, `email`

**Internal CRM**
- Login UI: `http://localhost:5173/login`
- CRM UI: `http://localhost:5173/crm`

---

## Auth Endpoints

```
POST /api/register/
POST /api/login/
POST /api/refresh/
```

Use the access token:
```
Authorization: Bearer <access_token>
```

---

## Lead Endpoints

```
POST /api/public/lead/          (public)
GET  /api/leads/                (auth)
POST /api/leads/                (auth)
GET  /api/leads/<id>/           (auth)
PATCH /api/leads/<id>/          (auth)
PATCH /api/leads/<id>/reassign/ (admin only)
GET  /api/dashboard/            (admin only)
```

---

## Pagination

Default page size: **3**

```
GET /api/leads/?page=2
```

---

## Admin

Create a superuser:
```powershell
python manage.py createsuperuser
```

Admin UI:
```
http://127.0.0.1:8000/admin/
```

Passwords created in admin are hashed correctly.

---

## Tests

```powershell
python manage.py test
```

---

## Notes

- Public lead creation is open by design (marketing entry point).
- Internal CRM is protected by JWT.
- Role-based access is enforced by `role` (ADMIN / AGENT).

---

If you want enhancements (dashboard UI, reassign UI, filters, role‑based views), just say the word.
