# RATS — Recruitment and Applicant Tracking System

A full-stack recruitment platform built with **Django**, **MySQL** (or SQLite
for zero-config local use), **Bootstrap 5**, and **Chart.js** — themed in a
black/glossy-violet aesthetic with glassmorphism panels and subtle animation.

## Features

- **Role-based accounts** — HR/Recruiter and Applicant roles with separate
  dashboards and permissions.
- **Job postings** — HR can create, edit, publish, and close roles.
  Applicants can search, filter, and browse open positions.
- **Applications** — resume + cover letter upload, per-application status
  tracking (Submitted → Shortlisted → Interview → Offered/Rejected), with a
  full status-change history log.
- **Interview scheduling** — HR can schedule interviews (on-site, video, or
  phone) and record outcomes.
- **Analytics dashboards** — live Chart.js charts: applicant status
  breakdown and applicants-per-job for HR; personal pipeline breakdown for
  applicants.
- **Secure auth** — Django's built-in hashing, CSRF protection, and
  role-based access decorators guarding every HR-only or applicant-only view.

## Tech stack

| Layer      | Technology                              |
|------------|------------------------------------------|
| Frontend   | HTML5, CSS3, Bootstrap 5, JavaScript, Chart.js |
| Backend    | Python 3, Django                        |
| Database   | MySQL (SQLite by default for easy setup) |
| Tools      | Django admin, management command for demo data |

## Quick start (local, SQLite — no database setup needed)

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies (skip mysqlclient if you hit build errors — it's
#    only required when USE_MYSQL=True)
pip install Django Pillow gunicorn

# 3. Apply migrations
python manage.py makemigrations
python manage.py migrate

# 4. (Optional) create your own superuser for /admin/
python manage.py createsuperuser

# 5. (Optional) load demo data — one HR account, one applicant account, three sample jobs
python manage.py seed_demo

# 6. Run the dev server
python manage.py runserver
```

Visit **http://127.0.0.1:8000/**.

If you ran `seed_demo`, sign in with:
- HR: `hr_demo` / `demopass123`
- Applicant: `applicant_demo` / `demopass123`

## Switching to MySQL

The project ships pointed at SQLite so it runs immediately with zero setup,
but the settings file has a MySQL configuration ready to go, matching the
project's original tech stack.

1. Install the MySQL client library:
   ```bash
   pip install mysqlclient
   ```
2. Create a database (e.g. via XAMPP's MySQL server, or plain MySQL):
   ```sql
   CREATE DATABASE rats_db CHARACTER SET utf8mb4;
   ```
3. Set environment variables before running Django (or edit `rats/settings.py`
   directly):
   ```bash
   export USE_MYSQL=True
   export DB_NAME=rats_db
   export DB_USER=root
   export DB_PASSWORD=yourpassword
   export DB_HOST=localhost
   export DB_PORT=3306
   ```
4. Run migrations again: `python manage.py migrate`

## Project layout

```
RATS/
├── manage.py
├── core_views.py            # landing page view
├── rats/                    # project settings, URLs, WSGI/ASGI
├── accounts/                # custom User model, roles, auth, profiles
├── jobs/                    # job postings (CRUD, search, filters)
├── applications/            # applications, resumes, status tracking
├── interviews/               # interview scheduling & outcomes
├── dashboard/                # HR & applicant analytics dashboards
├── templates/                # all HTML templates (black/violet theme)
├── static/
│   ├── css/style.css         # the glossy violet design system
│   └── js/main.js
└── requirements.txt
```

## Deployment notes

The abstract's deployment stack (Gunicorn + Nginx + Ubuntu Server) applies
directly:

1. `pip install -r requirements.txt` on the server.
2. Set `DEBUG=False`, a real `DJANGO_SECRET_KEY`, and `DJANGO_ALLOWED_HOSTS`
   as environment variables.
3. `python manage.py collectstatic` to gather static files into `staticfiles/`.
4. Run the app behind Gunicorn: `gunicorn rats.wsgi:application --bind 0.0.0.0:8000`.
5. Put Nginx in front to serve `static/` and `media/` and reverse-proxy to
   Gunicorn.

## Notes on this build

- Because this project was generated in an offline environment, migrations
  were **not** pre-generated or executed — running `makemigrations` and
  `migrate` yourself (as in Quick Start) creates them fresh against whichever
  database you choose. This also means you get a clean migration history.
- The visual theme (glassmorphism panels, gradient "glossy" headline text,
  animated buttons and progress bars) lives entirely in
  `static/css/style.css` — tweak the CSS variables at the top of the file to
  adjust the palette.
