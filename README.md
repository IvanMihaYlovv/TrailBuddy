# ⛰ TrailBuddy

TrailBuddy is a web application for hikers. Users share mountain trails, organize **group hikes**
that other people can join, save their favourite trails and write reviews.
The project is built with **Django**, **Django REST Framework**, **Celery + Redis** and **PostgreSQL**.

---

## Table of contents

1. [Features](#features)
2. [Tech stack](#tech-stack)
3. [Project structure](#project-structure)
4. [Database design](#database-design)
5. [Users, groups and permissions](#users-groups-and-permissions)
6. [Local setup](#local-setup)
7. [Environment variables](#environment-variables)
8. [Asynchronous tasks (Celery)](#asynchronous-tasks-celery)
9. [REST API](#rest-api)
10. [Tests](#tests)
11. [Deployment](#deployment)
12. [Security](#security)

---

## Features

**Public part (anonymous users)**
- Home page with statistics, newest and best rated trails, upcoming hikes (loaded from the REST API with JavaScript)
- Trails catalogue with search, filters (region, difficulty, tag, max length), sorting and pagination
- Regions list and region details
- Trail details with reviews and the upcoming hikes on the trail
- Group hikes (upcoming / past) and hike details
- Public user profiles
- About, Contact (the message is emailed to the admins by a Celery task) and API documentation pages
- Custom 403, 404 and 500 pages

**Private part (logged in users)**
- Register / login / logout, edit and delete own profile (with profile picture)
- Full CRUD for **Trails** (with photo upload), **Hikes** and **Reviews** - only for the owner (or a moderator)
- Join / leave group hikes, the organizer gets an email
- Cancelling a hike emails all participants
- Favourite trails, "My trails", "My hikes", "My reviews" pages
- "Recently viewed trails" saved in the session
- Last activity of every user is saved by a custom middleware

## Tech stack

| Part | Used |
|------|------|
| Backend | Python 3.11, Django 5.2 (LTS), Django REST Framework 3.18 |
| Database | PostgreSQL |
| Async | Celery 5 + Redis (worker and beat for periodic tasks) |
| Frontend | Django Template Engine, Bootstrap 5, custom CSS, a little vanilla JavaScript |
| Static files | WhiteNoise |
| Deployment | Gunicorn, Docker / docker-compose, Azure App Service (startup.sh) |

## Project structure

```
TrailBuddy/
├── manage.py
├── requirements.txt
├── .env.example            # sample environment configuration
├── Dockerfile / docker-compose.yml / startup.sh
├── templates/              # all templates (base.html, partials/, one folder per app, 403/404/500)
├── staticfiles/            # css, js, images
└── trailbuddy/             # the Django project
    ├── settings.py / urls.py / celery.py
    ├── accounts/           # custom user model, profile, register/login, groups, signals
    ├── common/             # home/about/contact, base model, mixins, validators, middleware,
    │                       # template tags, error pages, demo data command
    ├── trails/             # regions, tags and trails (CRUD, filters, favourites)
    ├── hikes/              # group hikes (CRUD, join/leave service, Celery tasks)
    ├── reviews/            # trail reviews (CRUD)
    └── api/                # REST API - serializers, permissions, API views
```

Every app has its own `tests/` folder.

## Database design

| Model | App | Relations |
|-------|-----|-----------|
| `AppUser` (extends `AbstractUser`) + `Profile` (one-to-one) | accounts | Profile ↔ Trail **many-to-many** (favourite trails) |
| `Region` | trails | |
| `Tag` | trails | |
| `Trail` | trails | **FK** → Region, **FK** → AppUser (owner), **M2M** → Tag |
| `Hike` | hikes | **FK** → Trail, **FK** → AppUser (organizer), **M2M** → AppUser (participants) |
| `Review` | reviews | **FK** → Trail, **FK** → AppUser (author) |

- `TimeStampedModel` is an abstract base model (created_at / updated_at) used by Trail, Hike and Review.
- Constraints: unique trail name per region, one review per user per trail.
- Custom permissions: `moderate_trail`, `moderate_hike`, `moderate_review`.
- A custom QuerySet for hikes (`Hike.objects.upcoming()`, `.past()`).
- The regions and tags are created by a data migration.

## Users, groups and permissions

The two groups are created automatically after `migrate` (`accounts/groups.py`):

| Group | Permissions |
|-------|-------------|
| **Hikers** | Every new user is added here (by a signal). Can add/change/delete **own** trails, hikes and reviews. |
| **Moderators** | Can edit/delete trails and reviews of **all** users, edit and cancel any hike, manage regions and tags. With `is_staff` they can use the admin site with these permissions only. |

The superuser has full access to the admin site.

## Local setup

**Requirements:** Python 3.11+, PostgreSQL. Redis is optional (see Celery below).

```bash
git clone <repository-url>
cd TrailBuddy

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS

pip install -r requirements.txt

copy .env.example .env          # Windows  (cp .env.example .env on Linux / macOS)
# open .env and set DB_PASSWORD (and the other values if needed)
```

Create the database in PostgreSQL (pgAdmin or psql):

```sql
CREATE DATABASE trailbuddy_db;
```

Then:

```bash
python manage.py migrate
python manage.py seed_demo_data      # optional - demo users, trails, hikes and reviews
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/

**Demo users** (after `seed_demo_data`) - password for all: `TrailBuddy2026!`

| Username | Group |
|----------|-------|
| ivan, maria, georgi | Hikers |
| moderator | Moderators (staff - can log in to /admin/) |

## Environment variables

All secrets are read from the `.env` file (with `python-dotenv`). See [.env.example](.env.example).

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | dev key (only for local use) |
| `DEBUG` | `True` / `False` | `True` |
| `ALLOWED_HOSTS` | comma separated hosts | `localhost,127.0.0.1` |
| `CSRF_TRUSTED_ORIGINS` | e.g. `https://trailbuddy.azurewebsites.net` | empty |
| `SERVE_MEDIA` | serve uploaded files with Django when `DEBUG=False` | `False` |
| `DB_ENGINE` | database backend | `django.db.backends.postgresql` |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL connection | `trailbuddy_db`, `postgres`, -, `127.0.0.1`, `5432` |
| `CELERY_TASK_ALWAYS_EAGER` | run tasks without Redis | `True` |
| `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` | Redis URL | `redis://127.0.0.1:6379/0` |
| `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL` | email settings | console backend |

## Asynchronous tasks (Celery)

| Task | When |
|------|------|
| `accounts.tasks.send_welcome_email` | after registration (post_save signal) |
| `hikes.tasks.notify_organizer_about_new_participant` | when somebody joins a hike |
| `hikes.tasks.notify_participants_hike_cancelled` | when the organizer cancels a hike |
| `common.tasks.send_contact_message` | after the contact form is sent |
| `hikes.tasks.send_hike_reminders` | **periodic** - every day at 08:00 (Celery Beat) |
| `hikes.tasks.close_finished_hikes` | **periodic** - every hour (Celery Beat) |

With `CELERY_TASK_ALWAYS_EAGER=True` (default) the tasks run right away, so the project works without Redis.
To use real background workers, start Redis, set `CELERY_TASK_ALWAYS_EAGER=False` and run:

```bash
celery -A trailbuddy worker --loglevel=info -P eventlet -E     # on Windows
celery -A trailbuddy worker --loglevel=info                    # on Linux
celery -A trailbuddy beat --loglevel=info
```

## REST API

The API page in the site (`/api/`) lists all endpoints and has a live demo.

| Method | Endpoint | Permission |
|--------|----------|------------|
| POST | `/api/login/` | anyone - returns a token |
| GET | `/api/regions/` | anyone |
| GET / POST | `/api/trails/` (`?difficulty=hard&region=rila`) | read: anyone, create: authenticated |
| GET / PUT / PATCH / DELETE | `/api/trails/<id>/` | read: anyone, change: owner or moderator |
| GET | `/api/hikes/upcoming/` | anyone |
| POST / DELETE | `/api/hikes/<id>/membership/` | authenticated - join / leave |

Authentication: Session or Token (`Authorization: Token <key>`). There is a custom permission
(`IsOwnerOrModeratorOrReadOnly`), nested serializers, a custom exception handler and throttling.

## Tests

```bash
python manage.py test
```

There are 60+ tests for models, validators, forms, views, permissions, template tags, Celery tasks and the API.

## Deployment

**Docker (everything together - web, PostgreSQL, Redis, Celery worker and beat):**

```bash
docker compose up --build
docker compose exec web python manage.py createsuperuser
```

**Azure App Service (Linux, Python 3.11):**
1. Create an *Azure Database for PostgreSQL* and an *Azure Cache for Redis* (or Redis Cloud).
2. Create a Web App and add all variables from `.env.example` in *Configuration → Application settings*
   (`DEBUG=False`, `ALLOWED_HOSTS=<your-app>.azurewebsites.net`, `CSRF_TRUSTED_ORIGINS=https://<your-app>.azurewebsites.net`).
3. Set the startup command to `bash startup.sh`.
4. Deploy from GitHub (Deployment Center).

Before deploying you can run `python manage.py check --deploy`.

## Security

- **SQL injection** - only the Django ORM is used, no raw SQL.
- **XSS** - template auto-escaping, `format_html` in custom filters, `textContent` in JavaScript.
- **CSRF** - `{% csrf_token %}` in every form, logout is a POST request.
- **Parameter tampering** - `OwnerOrModeratorRequiredMixin` checks the owner on every edit/delete, the owner
  is always set from `request.user`, never from the form, and disabled fields are ignored by Django.
- Secrets in environment variables, secure cookies and HSTS when `DEBUG=False`, API throttling,
  file size validation for uploads, password validators.
