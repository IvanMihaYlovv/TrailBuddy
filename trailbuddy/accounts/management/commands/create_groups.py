from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

HIKERS_PERMISSIONS = [
    'view_trail', 'add_trail', 'change_trail', 'delete_trail',
    'view_region', 'view_tag',
    'view_hike', 'add_hike', 'change_hike', 'delete_hike',
    'view_review', 'add_review', 'change_review', 'delete_review',
]

MODERATORS_PERMISSIONS = [
    'view_trail', 'change_trail', 'delete_trail', 'moderate_trail',
    'view_region', 'add_region', 'change_region',
    'view_tag', 'add_tag', 'change_tag', 'delete_tag',
    'view_hike', 'change_hike', 'moderate_hike',
    'view_review', 'change_review', 'delete_review', 'moderate_review',
    'view_appuser', 'view_profile',
]


class Command(BaseCommand):
    help = 'Creates the Hikers and Moderators groups with their permissions.'

    def handle(self, *args, **options):
        hikers, created = Group.objects.get_or_create(name='Hikers')
        hikers.permissions.set(Permission.objects.filter(codename__in=HIKERS_PERMISSIONS))

        moderators, created = Group.objects.get_or_create(name='Moderators')
        moderators.permissions.set(Permission.objects.filter(codename__in=MODERATORS_PERMISSIONS))

        self.stdout.write(self.style.SUCCESS('The groups Hikers and Moderators are ready.'))
