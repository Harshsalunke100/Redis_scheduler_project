# Redis Scheduler Practice Project: Step-by-Step Notes

## Goal
Build a simple Django project to understand how Redis + Celery + Scheduler works for delayed/background tasks.

## Step-by-Step Creation

1. Created Django project and app
- Project: `config`
- App: `core`
- Why: keep project-level config separate from app business logic.

2. Installed packages
- `django`, `celery`, `redis`, `django-celery-beat`, `djangorestframework`
- Why:
  - Django: web API
  - Celery: background tasks
  - Redis: broker/storage for queued tasks
  - Celery Beat: scheduler
  - DRF: API support

3. Updated `config/settings.py`
- Added apps: `core`, `django_celery_beat`, `rest_framework`
- Added Celery Redis config:
  - `CELERY_BROKER_URL`
  - `CELERY_RESULT_BACKEND`
- Added beat schedule:
  - periodic run of `core.tasks.run_due_reminders`
- Why: connect Django and Celery using Redis and configure periodic scheduling.

4. Created `config/celery.py`
- Initializes Celery app for the project.
- Loads Django settings with `namespace="CELERY"`.
- Autodiscovers tasks from apps.
- Why: this is the entry point Celery worker/beat uses.

5. Updated `config/__init__.py`
- Imports celery app as `celery_app`.
- Why: ensures Celery app is loaded when Django starts.

6. Created models in `core/models.py`
- `OTP`: stores code, expiry timestamp, active status.
- `Reminder`: stores message, run time, done status.
- Why: persist tasks/data in DB.

7. Created tasks in `core/tasks.py`
- `delete_otp_task(otp_id)`: expires OTP in background.
- `run_due_reminders()`: finds due reminders (`run_at <= now`) and executes them.
- Why: actual async job logic belongs in tasks.

8. Added APIs in `core/views.py`
- `POST /generate-otp/`: create OTP + schedule expiry after 60s.
- `POST /create-reminder/`: save reminder for future execution.
- Why: user-facing entry points to create delayed jobs.

9. Added routes in `config/urls.py`
- Mapped the two endpoints.
- Why: expose APIs.

10. Ran migrations
- `python manage.py makemigrations`
- `python manage.py migrate`
- Why: create DB tables for models.

11. Ran 3 processes
- Django server
- Celery worker
- Celery beat
- Why:
  - Django accepts requests
  - Beat schedules due tasks
  - Worker executes tasks

12. Tested reminder API
- Used PowerShell `Invoke-RestMethod` to create reminders.
- API gives immediate response; task executes later in worker logs.

## Why each important file exists

- `config/settings.py`: project configuration, installed apps, Redis/Celery settings, beat schedule.
- `config/celery.py`: Celery app setup.
- `config/__init__.py`: Celery app auto-load hook.
- `core/models.py`: DB schema (OTP, Reminder).
- `core/tasks.py`: async task logic.
- `core/views.py`: API layer.
- `config/urls.py`: endpoint routing.
- `.gitignore`: prevents committing local files (`venv`, db, caches, beat state).

## Runtime flow

1. Client calls Django API.
2. Django saves data + schedules task.
3. Task is queued in Redis.
4. Celery Beat sends periodic scheduled jobs.
5. Celery Worker executes tasks.
6. Result appears in worker logs and DB updates.

## Common mistake to avoid

- Do not put task logic in `core/migrations/tasks.py`.
- Correct location is `core/tasks.py`.

