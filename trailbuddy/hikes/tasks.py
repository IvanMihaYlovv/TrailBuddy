import logging
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from trailbuddy.hikes.models import Hike

logger = logging.getLogger('trailbuddy')


@shared_task
def notify_organizer_about_new_participant(hike_id, participant_username):
    try:
        hike = Hike.objects.get(pk=hike_id)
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
    try:
        hike = Hike.objects.get(pk=hike_id)
    except Hike.DoesNotExist:
        return 0

    sent = 0

    for participant in hike.participants.all():
        send_mail(
            subject=f'The hike "{hike.title}" was cancelled',
            message=f'Hi {participant.username},\n\n'
                    f'Unfortunately the hike "{hike.title}" was cancelled by the organizer.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[participant.email],
            fail_silently=True,
        )
        sent += 1

    return sent


# runs every morning with Celery Beat
@shared_task
def send_hike_reminders():
    now = timezone.now()
    hikes = Hike.objects.filter(
        status='planned',
        start_datetime__range=(now, now + timedelta(days=1)),
    )

    sent = 0

    for hike in hikes:
        people = list(hike.participants.all())
        people.append(hike.organizer)

        for person in people:
            send_mail(
                subject=f'Reminder: "{hike.title}" starts soon',
                message=f'Hi {person.username},\n\n'
                        f'Do not forget - "{hike.title}" on the trail {hike.trail.name} starts at '
                        f'{timezone.localtime(hike.start_datetime):%d.%m.%Y %H:%M}.\n'
                        f'Meeting point: {hike.meeting_point}',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[person.email],
                fail_silently=True,
            )
            sent += 1

    logger.info(f'Sent {sent} hike reminders.')
    return sent


# runs every hour with Celery Beat
@shared_task
def close_finished_hikes():
    hikes = Hike.objects.filter(
        status='planned',
        start_datetime__lt=timezone.now() - timedelta(hours=12),
    )

    count = hikes.count()
    hikes.update(status='finished')

    logger.info(f'{count} hikes were marked as finished.')
    return count
