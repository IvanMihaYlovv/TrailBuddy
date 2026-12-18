from django.test import TestCase
from django.urls import reverse

from trailbuddy.common.tests.helpers import create_user, create_trail
from trailbuddy.trails.models import Trail, Region


class TrailViewsTests(TestCase):
    def setUp(self):
        self.owner = create_user('ivan')
        self.other = create_user('maria')
        self.trail = create_trail(self.owner)

    def test_trail_list_when_filtered_by_difficulty__should_return_only_matching(self):
        create_trail(self.owner, name='Easy Walk', difficulty='easy')

        response = self.client.get(reverse('trail-list'), {'difficulty': 'easy'})

        self.assertEqual(['Easy Walk'], [t.name for t in response.context['trails']])

    def test_create_trail_when_anonymous__should_redirect_to_login(self):
        url = reverse('trail-create')

        response = self.client.get(url)

        self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_create_trail_when_valid__should_set_owner_and_redirect_to_details(self):
        self.client.force_login(self.other)

        response = self.client.post(reverse('trail-create'), {
            'name': 'Botev Peak',
            'description': 'The highest peak of Stara Planina, via Rai hut.',
            'region': Region.objects.get(name='Stara Planina').pk,
            'difficulty': 'hard',
            'length_km': '18',
            'elevation_gain': '1400',
            'duration_hours': '8',
            'start_point': 'Kalofer',
        })

        trail = Trail.objects.get(name='Botev Peak')
        self.assertRedirects(response, trail.get_absolute_url())
        self.assertEqual(self.other, trail.owner)

    def test_edit_trail_of_other_user__should_be_forbidden(self):
        self.client.force_login(self.other)

        response = self.client.post(reverse('trail-edit', kwargs={'pk': self.trail.pk}), {'name': 'Hacked'})

        self.assertEqual(403, response.status_code)
