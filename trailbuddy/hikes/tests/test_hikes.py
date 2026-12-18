from datetime import timedelta

from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from trailbuddy.common.tests.helpers import create_user, create_trail, create_hike
from trailbuddy.hikes.choices import HikeStatusChoices
from trailbuddy.hikes.forms import HikeCreateForm
from trailbuddy.hikes.models import Hike
from trailbuddy.hikes.services import HikeMembershipService, HikeMembershipError
from trailbuddy.hikes.tasks import send_hike_reminders, close_finished_hikes


class HikeMembershipServiceTests(TestCase):
    def setUp(self):
        self.organizer = create_user('ivan')
        self.hiker = create_user('maria')
        self.hike = create_hike(self.organizer, create_trail(self.organizer), max_participants=2)

    def test_join__should_add_participant_and_email_organizer(self):
        mail.outbox.clear()

        HikeMembershipService(self.hike, self.hiker).join()

        self.assertTrue(self.hike.is_participant(self.hiker))
        self.assertEqual(['ivan@example.com'], mail.outbox[0].to)

    def test_join_when_organizer__should_raise(self):
        with self.assertRaises(HikeMembershipError):
            HikeMembershipService(self.hike, self.organizer).join()

    def test_join_when_full__should_raise(self):
        self.hike.participants.add(create_user('a'), create_user('b'))

        with self.assertRaises(HikeMembershipError):
            HikeMembershipService(self.hike, self.hiker).join()

    def test_leave_when_not_participant__should_raise(self):
        with self.assertRaises(HikeMembershipError):
            HikeMembershipService(self.hike, self.hiker).leave()


class HikeFormAndViewsTests(TestCase):
    def setUp(self):
        self.organizer = create_user('ivan')
        self.trail = create_trail(self.organizer)

    def test_hike_form_when_start_in_past__should_be_invalid(self):
        form = HikeCreateForm(data={
            'title': 'Old hike',
            'trail': self.trail.pk,
            'start_datetime': (timezone.now() - timedelta(days=1)).strftime('%Y-%m-%dT%H:%M'),
            'meeting_point': 'Somewhere',
            'max_participants': 5,
        })

        self.assertFalse(form.is_valid())
        self.assertIn('start_datetime', form.errors)

    def test_create_hike__should_set_organizer_and_redirect(self):
        self.client.force_login(self.organizer)

        response = self.client.post(reverse('hike-create'), {
            'title': 'Sunrise on Musala',
            'trail': self.trail.pk,
            'start_datetime': (timezone.now() + timedelta(days=2)).strftime('%Y-%m-%dT%H:%M'),
            'meeting_point': 'Borovets',
            'max_participants': 8,
        })

        hike = Hike.objects.get(title='Sunrise on Musala')
        self.assertRedirects(response, hike.get_absolute_url())
        self.assertEqual(self.organizer, hike.organizer)

    def test_join_view__should_add_user_and_redirect(self):
        hike = create_hike(self.organizer, self.trail)
        hiker = create_user('maria')
        self.client.force_login(hiker)

        response = self.client.post(reverse('hike-join', kwargs={'pk': hike.pk}))

        self.assertRedirects(response, hike.get_absolute_url())
        self.assertTrue(hike.is_participant(hiker))

    def test_cancel_hike__should_email_participants(self):
        hike = create_hike(self.organizer, self.trail)
        hike.participants.add(create_user('maria'))
        self.client.force_login(self.organizer)
        mail.outbox.clear()

        self.client.post(reverse('hike-edit', kwargs={'pk': hike.pk}), {
            'title': hike.title,
            'start_datetime': timezone.localtime(hike.start_datetime).strftime('%Y-%m-%dT%H:%M'),
            'meeting_point': hike.meeting_point,
            'max_participants': hike.max_participants,
            'status': HikeStatusChoices.CANCELLED,
        })

        hike.refresh_from_db()
        self.assertEqual(HikeStatusChoices.CANCELLED, hike.status)
        self.assertEqual(['maria@example.com'], mail.outbox[0].to)


class HikePeriodicTasksTests(TestCase):
    def setUp(self):
        self.organizer = create_user('ivan')
        self.trail = create_trail(self.organizer)

    def test_send_hike_reminders__should_email_only_hikes_in_next_day(self):
        tomorrow_hike = create_hike(self.organizer, self.trail, days_from_now=0.5)
        tomorrow_hike.participants.add(create_user('maria'))
        create_hike(self.organizer, self.trail, days_from_now=5, title='Far away hike')
        mail.outbox.clear()

        sent = send_hike_reminders()

        self.assertEqual(2, sent)  # the participant and the organizer

    def test_close_finished_hikes__should_mark_old_hikes_finished(self):
        old_hike = create_hike(self.organizer, self.trail, days_from_now=-2)

        close_finished_hikes()

        old_hike.refresh_from_db()
        self.assertEqual(HikeStatusChoices.FINISHED, old_hike.status)
