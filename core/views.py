import json
import random
from datetime import timedelta

from django.http import JsonResponse
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.csrf import csrf_exempt

from core.models import OTP, Reminder
from core.tasks import delete_otp_task


@csrf_exempt
def generate_otp(request):
    if request.method != "POST":
        return JsonResponse({"error": "Use POST method"}, status=405)

    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON body"}, status=400)

    user_identifier = payload.get("user_identifier", "demo_user")
    code = f"{random.randint(0, 999999):06d}"
    expires_at = timezone.now() + timedelta(seconds=60)

    otp = OTP.objects.create(
        user_identifier=user_identifier,
        code=code,
        expires_at=expires_at,
    )

    delete_otp_task.apply_async(args=[otp.id], countdown=60)

    return JsonResponse(
        {
            "otp_id": otp.id,
            "user_identifier": user_identifier,
            "otp": code,
            "expires_at": expires_at.isoformat(),
            "note": "OTP auto-expires in 60 seconds",
        },
        status=201,
    )


@csrf_exempt
def create_reminder(request):
    if request.method != "POST":
        return JsonResponse({"error": "Use POST method"}, status=405)

    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON body"}, status=400)

    message = payload.get("message")
    run_at_raw = payload.get("run_at")

    if not message or not run_at_raw:
        return JsonResponse(
            {"error": 'Both "message" and "run_at" are required'},
            status=400,
        )

    run_at = parse_datetime(run_at_raw)
    if run_at is None:
        return JsonResponse(
            {"error": "Invalid datetime. Example: 2026-02-16T22:30:00"},
            status=400,
        )

    if timezone.is_naive(run_at):
        run_at = timezone.make_aware(run_at, timezone.get_current_timezone())

    reminder = Reminder.objects.create(message=message, run_at=run_at)

    return JsonResponse(
        {
            "reminder_id": reminder.id,
            "message": reminder.message,
            "run_at": reminder.run_at.isoformat(),
            "note": "Will be processed by scheduler",
        },
        status=201,
    )
