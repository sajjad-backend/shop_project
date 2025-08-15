from celery import shared_task
from django.utils import timezone
from .models import OtpCode

@shared_task
def delete_expired_otps():
    expiration_time = timezone.now() - timezone.timedelta(minutes=5)
    deleted_count, _ = OtpCode.objects.filter(created_at__lt=expiration_time).delete()
    return f"Deleted {deleted_count} expired OTP codes."
