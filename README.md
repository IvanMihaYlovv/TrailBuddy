# TrailBuddy

TrailBuddy is a Django web application for people who love hiking. Users can share mountain trails,
organize group hikes that other users can join, add trails to their favourites and write reviews.

This is my individual project for the Django Advanced course at SoftUni.

**Live demo:** https://trailbuddy-qs9c.onrender.com

(The site is on the free plan of Render, so the first load after a pause can take about 50 seconds.)

## Main features

**For everyone (without login):**
- home page with the newest trails, best rated trails and upcoming hikes
- list of all trails with search, filters, sorting and pagination
- regions and trail details (with reviews)
- list of group hikes (upcoming and past) and hike details
- user profiles
- about, contact and API pages

**For logged in users:**
- register, login, logout, edit and delete profile (with profile picture)
- create, edit and delete trails (with photo), hikes and reviews - only the owner can change them
- join and leave hikes
- favourite trails, "My trails", "My hikes" and "My reviews" pages

## Technologies

- Python 3.11
- Django 5.2
- Django REST Framework
- PostgreSQL
- Celery + Redis
- Bootstrap 5

## Apps

- `accounts` - custom user model (extends `AbstractUser`), profile, register / login, groups
- `common` - home, about and contact pages, base model, mixins, validators, middleware, template tags
- `trails` - regions, tags and trails
- `hikes` - group hikes and the Celery tasks for them
- `reviews` - reviews for the trails
- `api` - the REST API

## Models

- `AppUser` + `Profile` (one-to-one)
- `Region`
- `Tag`
- `Trail` - foreign keys to `Region` and `AppUser`, many-to-many to `Tag`
- `Hike` - foreign keys to `Trail` and `AppUser`, many-to-many to `AppUser` (participants)
- `Review` - foreign keys to `Trail` and `AppUser`
- `Profile` has a many-to-many to `Trail` (favourite trails)

## Groups

- **Hikers** - every new user is added to this group. They can create and change only their own trails, hikes and reviews.
- **Moderators** - can edit and delete the trails, hikes and reviews of all users and manage regions and tags in the admin site
  (the user must also have `is_staff`).

The groups are created with the command `python manage.py create_groups`.

## How to run the project

1. Clone the repository and create a virtual environment:

```
git clone <repository-url>
cd TrailBuddy
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Create a database in PostgreSQL:

```
CREATE DATABASE trailbuddy_db;
```

3. Copy `.env.example` to `.env` and write your PostgreSQL password in `DB_PASSWORD`.

4. Run the migrations, create the groups (Hikers and Moderators) and start the server:

```
python manage.py migrate
python manage.py create_groups
python manage.py createsuperuser
python manage.py runserver
```

5. (Optional) Add demo data:

```
python manage.py seed_demo_data
```

It creates the users `ivan`, `maria`, `georgi` (Hikers) and `moderator` (Moderators). The password for all of them is `TrailBuddy2026!`.

## .env file

```
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=
SERVE_MEDIA=False

DB_ENGINE=django.db.backends.postgresql
DB_NAME=trailbuddy_db
DB_USER=postgres
DB_PASSWORD=your-postgres-password
DB_HOST=127.0.0.1
DB_PORT=5432

CELERY_TASK_ALWAYS_EAGER=True
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0

EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

## Celery

Tasks:
- welcome email after registration
- email to the organizer when somebody joins a hike
- email to the participants when a hike is cancelled
- contact form message to the admins
- reminder emails for the hikes in the next 24 hours (every day at 08:00, Celery Beat)
- marking the old hikes as finished (every hour, Celery Beat)

When `CELERY_TASK_ALWAYS_EAGER=True` the tasks run without Redis. To run them with Redis, set it to `False` and start:

```
celery -A trailbuddy worker --loglevel=info -P eventlet -E
celery -A trailbuddy beat --loglevel=info
```

## REST API

| Method | URL | Who can use it |
|--------|-----|----------------|
| POST | `/api/login/` | everyone (returns a token) |
| GET | `/api/regions/` | everyone |
| GET, POST | `/api/trails/` | GET - everyone, POST - logged in users |
| GET, PUT, PATCH, DELETE | `/api/trails/<id>/` | GET - everyone, the rest - owner or moderator |
| GET | `/api/hikes/upcoming/` | everyone |
| POST, DELETE | `/api/hikes/<id>/membership/` | logged in users (join / leave) |

## Tests

There are 33 tests for the models, forms, validators, views, permissions, Celery tasks and the API.

```
python manage.py test
```

## Deployment

The project is deployed on **Render**: https://trailbuddy-qs9c.onrender.com

- Web Service (Python 3.11) connected to this GitHub repository - every push to `main` deploys the site again
- Render PostgreSQL database
- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- Start command: `python manage.py migrate --noinput && python manage.py create_groups && python manage.py seed_demo_data && (python manage.py createsuperuser --noinput || true) && gunicorn trailbuddy.wsgi:application --bind 0.0.0.0:$PORT`
- Environment variables: the ones from `.env.example` with `DEBUG=False`, `ALLOWED_HOSTS=.onrender.com`,
  `CSRF_TRUSTED_ORIGINS=https://*.onrender.com`, `SERVE_MEDIA=True`, plus `DJANGO_SUPERUSER_USERNAME`,
  `DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_PASSWORD` for the admin user

On the live site you can log in with the demo users `ivan`, `maria`, `georgi` or `moderator` (password `TrailBuddy2026!`).
