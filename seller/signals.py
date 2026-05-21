from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from myapp.models import CustomUser

@receiver(post_save, sender=CustomUser)
def send_verification_email(sender, instance, created, **kwargs):
    if instance.role == "Seller":
        if not created and instance.is_verified:
            subject = "✅ Seller Account Verified!"
            message = f"""
Hi {instance.name},

Great news! Your seller account on Pet Adoption Hub has been verified by the admin.

You can now login and start managing your pet listings!


Best regards,  
Pet Adoption Hub Team
"""
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [instance.email])
