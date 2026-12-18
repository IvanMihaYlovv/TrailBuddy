import os
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.utils import timezone

from trailbuddy.hikes.models import Hike
from trailbuddy.trails.models import Region, Trail

UserModel = get_user_model()


def create_groups():
    call_command('create_groups', stdout=open(os.devnull, 'w'))


def create_user(username='ivan', moderator=False):
    if not Group.objects.exists():
        create_groups()

    user = UserModel.objects.create_user(username, f'{username}@example.com', 'StrongPass123!')

    if moderator:
        user.groups.add(Group.objects.get(name='Moderators'))

    return UserModel.objects.get(pk=user.pk)  # fresh object - no cached permissions


def create_trail(owner, name='Musala Peak', region=None, **kwargs):
    if region is None:
        region, _ = Region.objects.get_or_create(name='Rila')

    data = {
        'description': 'A beautiful trail to the highest peak on the Balkans.',
        'length_km': 12,
        'duration_hours': 5,
        'elevation_gain': 900,
        'start_point': 'Borovets',
        'difficulty': 'moderate',
    }
    data.update(kwargs)

    return Trail.objects.create(name=name, region=region, owner=owner, **data)


def create_hike(organizer, trail, days_from_now=3, **kwargs):
    return Hike.objects.create(
        title=kwargs.pop('title', 'Weekend on Musala'),
        trail=trail,
        organizer=organizer,
        start_datetime=timezone.now() + timedelta(days=days_from_now),
        meeting_point='Borovets centre',
        **kwargs,
    )
