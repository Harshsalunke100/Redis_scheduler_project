from celery import shared_task
from django.utils import timezone

from core.models import OTP, Reminder


@shared_task
def delete_otp_task(otp_id: int):
    try:
        otp = OTP.objects.get(id=otp_id, is_active=True)
    except OTP.DoesNotExist:
        return f"OTP {otp_id} already inactive or missing"

    otp.is_active = False
    otp.save(update_fields=["is_active"])
    return f"OTP {otp_id} expired"


@shared_task
def run_due_reminders():
    now = timezone.now()
    reminders = Reminder.objects.filter(is_done=False, run_at__lte=now)
    executed = 0

    for reminder in reminders:
        print(f"Reminder Triggered: {reminder.message}")
        reminder.is_done = True
        reminder.save(update_fields=["is_done"])
        executed += 1

    return f"Executed {executed} reminders"
