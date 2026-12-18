from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase

from trailbuddy.accounts.models import Profile
from trailbuddy.common.tests.helpers import create_groups

UserModel = get_user_model()


class AppUserSignalsTests(TestCase):
    def setUp(self):
        create_groups()

    def test_create_user__should_create_profile(self):
        user = UserModel.objects.create_user('ivan', 'ivan@example.com', 'StrongPass123!')

        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_create_user__should_add_user_to_hikers_group(self):
        user = UserModel.objects.create_user('ivan', 'ivan@example.com', 'StrongPass123!')

        self.assertTrue(user.groups.filter(name='Hikers').exists())

    def test_create_user__should_send_welcome_email(self):
        UserModel.objects.create_user('ivan', 'ivan@example.com', 'StrongPass123!')

        self.assertEqual(1, len(mail.outbox))
        self.assertIn('Welcome', mail.outbox[0].subject)

    def test_create_user_when_no_email__should_raise(self):
        with self.assertRaises(ValueError):
            UserModel.objects.create_user('ivan', '', 'StrongPass123!')
