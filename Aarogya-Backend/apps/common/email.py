from django.conf import settings
from django.core.mail import send_mail


def send_otp_email(to_email: str, otp: str) -> None:
    subject = "Your Aarogyadoot password reset OTP"
    message = f"Your OTP for resetting the password is: {otp}. It is valid for 10 minutes."
    from_email = settings.DEFAULT_FROM_EMAIL
    send_mail(subject, message, from_email, [to_email], fail_silently=False)
