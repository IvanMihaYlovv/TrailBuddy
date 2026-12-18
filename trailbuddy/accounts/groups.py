from django.apps import apps
from django.contrib.auth.management import create_permissions
from django.contrib.auth.models import Group, Permission

GROUPS_PERMISSIONS = {
    'Hikers': [
        'trails.view_trail', 'trails.add_trail', 'trails.change_trail', 'trails.delete_trail',
        'trails.view_region', 'trails.view_tag',
        'hikes.view_hike', 'hikes.add_hike', 'hikes.change_hike', 'hikes.delete_hike',
        'reviews.view_review', 'reviews.add_review', 'reviews.change_review', 'reviews.delete_review',
    ],
    'Moderators': [
        'trails.view_trail', 'trails.change_trail', 'trails.delete_trail', 'trails.moderate_trail',
        'trails.view_region', 'trails.add_region', 'trails.change_region',
        'trails.view_tag', 'trails.add_tag', 'trails.change_tag', 'trails.delete_tag',
        'hikes.view_hike', 'hikes.change_hike', 'hikes.moderate_hike',
        'reviews.view_review', 'reviews.change_review', 'reviews.delete_review', 'reviews.moderate_review',
        'accounts.view_appuser', 'accounts.view_profile',
    ],
}


def setup_groups():
    # make sure the permissions of all apps exist before adding them to the groups
    for app_config in apps.get_app_configs():
        create_permissions(app_config, verbosity=0)

    for group_name, permissions in GROUPS_PERMISSIONS.items():
        group, created = Group.objects.get_or_create(name=group_name)

        for perm in permissions:
            app_label, codename = perm.split('.')
            permission = Permission.objects.filter(
                content_type__app_label=app_label,
                codename=codename,
            ).first()

            if permission:
                group.permissions.add(permission)


def create_groups_after_migrate(sender, **kwargs):
    setup_groups()
