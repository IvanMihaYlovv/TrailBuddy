import logging

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger('trailbuddy')


@shared_task
def send_welcome_email(username, email):
    try:
        send_mail(
            subject='Welcome to TrailBuddy!',
            message=f'Hi {username},\n\n'
                    f'Thank you for joining TrailBuddy. '
                    f'Now you can share trails, organize hikes and review the places you visited.\n\n'
                    f'See you on the trail!',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
        )
    except Exception as e:
        logger.error(f'Could not send welcome email to {email}: {e}')
        return False

    return True
