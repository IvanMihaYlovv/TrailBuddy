from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

from trailbuddy.accounts.models import Profile
from trailbuddy.accounts.tasks import send_welcome_email

UserModel = get_user_model()


@receiver(post_save, sender=UserModel)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

        hikers_group = Group.objects.filter(name='Hikers').first()

        if hikers_group:
            instance.groups.add(hikers_group)

        if instance.email:
            send_welcome_email.delay(instance.username, instance.email)
