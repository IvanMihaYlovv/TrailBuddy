import logging

from celery import shared_task
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail

logger = logging.getLogger('trailbuddy')

UserModel = get_user_model()


@shared_task
def send_contact_message(name, email, subject, message):
    admin_emails = list(
        UserModel.objects.filter(is_superuser=True).exclude(email='').values_list('email', flat=True)
    )

    if not admin_emails:
        logger.warning('There are no admins to receive the contact message.')
        return False

    send_mail(
        subject=f'[TrailBuddy contact] {subject}',
        message=f'From: {name} <{email}>\n\n{message}',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=admin_emails,
        fail_silently=True,
    )

    return True
