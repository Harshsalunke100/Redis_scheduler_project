from django.db import models


class OTP(models.Model):
    user_identifier = models.CharField(max_length=100)
    code = models.CharField(max_length=6)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def __str__(self):
        return f"OTP({self.user_identifier}, active={self.is_active})"


class Reminder(models.Model):
    message = models.CharField(max_length=255)
    run_at = models.DateTimeField()
    is_done = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reminder({self.message[:20]}, done={self.is_done})"
