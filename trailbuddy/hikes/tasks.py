import logging
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail, send_mass_mail
from django.utils import timezone

from trailbuddy.hikes.choices import HikeStatusChoices
from trailbuddy.hikes.models import Hike

logger = logging.getLogger('trailbuddy')


@shared_task
def notify_organizer_about_new_participant(hike_id, participant_username):
    try:
        hike = Hike.objects.select_related('organizer').get(pk=hike_id)
    except Hike.DoesNotExist:
        logger.warning(f'Hike with id {hike_id} does not exist anymore.')
        return False

    send_mail(
        subject=f'New participant in "{hike.title}"',
        message=f'Hi {hike.organizer.username},\n\n'
                f'{participant_username} just joined your hike "{hike.title}".\n'
                f'Free spots left: {hike.spots_left}.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[hike.organizer.email],
        fail_silently=True,
    )

    return True


@shared_task
def notify_participants_hike_cancelled(hike_id):
    hike = Hike.objects.filter(pk=hike_id).first()

    if hike is None:
        return 0

    messages = [
        (
            f'The hike "{hike.title}" was cancelled',
            f'Hi {participant.username},\n\n'
            f'Unfortunately the hike "{hike.title}" on {hike.start_datetime:%d.%m.%Y %H:%M} was cancelled '
            f'by the organizer.',
            settings.DEFAULT_FROM_EMAIL,
            [participant.email],
        )
        for participant in hike.participants.all()
        if participant.email
    ]

    return send_mass_mail(messages, fail_silently=True)


@shared_task
def send_hike_reminders():
    """Periodic task (Celery Beat) - reminds everyone who has a hike in the next 24 hours."""
    now = timezone.now()
    hikes = Hike.objects.filter(
        status=HikeStatusChoices.PLANNED,
        start_datetime__range=(now, now + timedelta(days=1)),
    ).select_related('trail', 'organizer').prefetch_related('participants')

    sent = 0

    for hike in hikes:
        people = list(hike.participants.all()) + [hike.organizer]

        messages = [
            (
                f'Reminder: "{hike.title}" starts soon',
                f'Hi {person.username},\n\n'
                f'Do not forget - "{hike.title}" on the trail {hike.trail.name} starts at '
                f'{timezone.localtime(hike.start_datetime):%d.%m.%Y %H:%M}.\n'
                f'Meeting point: {hike.meeting_point}',
                settings.DEFAULT_FROM_EMAIL,
                [person.email],
            )
            for person in people
            if person.email
        ]

        sent += send_mass_mail(messages, fail_silently=True)

    logger.info(f'Sent {sent} hike reminders.')
    return sent


@shared_task
def close_finished_hikes():
    """Periodic task (Celery Beat) - marks the planned hikes that already took place as finished."""
    updated = Hike.objects.filter(
        status=HikeStatusChoices.PLANNED,
        start_datetime__lt=timezone.now() - timedelta(hours=12),
    ).update(status=HikeStatusChoices.FINISHED)

    logger.info(f'{updated} hikes were marked as finished.')
    return updated
