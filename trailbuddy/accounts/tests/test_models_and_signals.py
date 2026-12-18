from datetime import date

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


class ProfileModelTests(TestCase):
    def setUp(self):
        self.user = UserModel.objects.create_user('ivan', 'ivan@example.com', 'StrongPass123!')
        self.profile = self.user.profile

    def test_get_full_name_when_no_names__should_return_username(self):
        self.assertEqual('ivan', self.profile.get_full_name())

    def test_get_full_name_when_has_names__should_return_them(self):
        self.profile.first_name = 'Ivan'
        self.profile.last_name = 'Petrov'

        self.assertEqual('Ivan Petrov', self.profile.get_full_name())

    def test_age_when_date_of_birth_set__should_calculate_years(self):
        today = date.today()
        self.profile.date_of_birth = date(today.year - 20, 1, 1)

        self.assertEqual(20, self.profile.age)
