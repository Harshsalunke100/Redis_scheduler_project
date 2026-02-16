# Redis Scheduler Practice (Django + Celery + Redis)

Simple practice project to understand delayed/background execution:
- OTP auto-expiry after 60 seconds
- Reminder execution at a future time

## Tech Stack
- Django
- Redis (Memurai or Redis server on `localhost:6379`)
- Celery
- Celery Beat

## Project Structure
- `config/settings.py` -> Django + Celery config
- `config/celery.py` -> Celery app initialization
- `core/models.py` -> `OTP`, `Reminder`
- `core/tasks.py` -> background jobs
- `core/views.py` -> API endpoints
- `config/urls.py` -> routes

## Prerequisites
- Python 3.11+
- Redis running locally (`127.0.0.1:6379`)
- Virtual environment active

## Install
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install django celery redis django-celery-beat djangorestframework
```

## Migrate DB
```powershell
python manage.py makemigrations
python manage.py migrate
```

## Run (3 terminals)

1. Django server
```powershell
python manage.py runserver
```

2. Celery worker
```powershell
celery -A config worker -l info --pool=solo
```

3. Celery beat
```powershell
celery -A config beat -l info
```

## Test APIs (PowerShell)

### Create reminder
```powershell
$body = '{"message":"Study Redis","run_at":"2026-02-16T18:35:00"}'
Invoke-RestMethod -Method POST `
  -Uri "http://127.0.0.1:8000/create-reminder/" `
  -Headers @{"Content-Type"="application/json"} `
  -Body $body
```

### Generate OTP
```powershell
$body = '{"user_identifier":"harsh"}'
Invoke-RestMethod -Method POST `
  -Uri "http://127.0.0.1:8000/generate-otp/" `
  -Headers @{"Content-Type"="application/json"} `
  -Body $body
```

## Expected Behavior
- API responds immediately after request.
- Actual reminder execution appears later in Celery worker logs:
  - `Reminder Triggered: <message>`
- Beat logs show periodic scheduling:
  - `Sending due task ...`

## Timezone Note
- `run_at` uses your Django timezone (`TIME_ZONE` in `config/settings.py`).
- If reminder does not trigger at local clock time, set `TIME_ZONE` correctly (for example, `Asia/Kolkata`) and restart server/worker/beat.

## Troubleshooting

- PowerShell `curl` issue:
  - Use `Invoke-RestMethod` or `curl.exe` (not plain `curl` alias).
- No task execution:
  - Ensure worker and beat are both running.
  - Ensure Redis is running on port `6379`.
  - Verify `run_at` and timezone.

