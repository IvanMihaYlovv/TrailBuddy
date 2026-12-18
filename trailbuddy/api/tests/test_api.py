from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse

from trailbuddy.common.tests.helpers import create_user, create_trail, create_hike
from trailbuddy.trails.models import Region, Trail, Tag


class TrailApiTests(APITestCase):
    def setUp(self):
        self.owner = create_user('ivan')
        self.other = create_user('maria')
        self.trail = create_trail(self.owner)

    def test_list_trails_as_anonymous__should_return_200(self):
        response = self.client.get(reverse('api-trail-list'))

        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertEqual(1, len(response.data))

    def test_create_trail_as_anonymous__should_return_401_or_403(self):
        response = self.client.post(reverse('api-trail-list'), {'name': 'Test'})

        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_create_trail_with_token__should_create_with_owner(self):
        login_response = self.client.post(reverse('api-login'), {'username': 'maria', 'password': 'StrongPass123!'})
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {login_response.data['token']}")

        response = self.client.post(reverse('api-trail-list'), {
            'name': 'Vihren',
            'description': 'The highest peak of Pirin mountain, a classic route.',
            'region': Region.objects.get(name='Pirin').pk,
            'difficulty': 'hard',
            'length_km': '10',
            'duration_hours': '6',
            'start_point': 'Vihren hut',
            'tags': [Tag.objects.get(name='Peak').pk],
        }, format='json')

        self.assertEqual(status.HTTP_201_CREATED, response.status_code)
        self.assertEqual(self.other, Trail.objects.get(name='Vihren').owner)

    def test_update_trail_of_other_user__should_return_403(self):
        self.client.force_authenticate(self.other)

        response = self.client.patch(reverse('api-trail-details', kwargs={'pk': self.trail.pk}), {'name': 'Hacked'})

        self.assertEqual(status.HTTP_403_FORBIDDEN, response.status_code)
        self.assertEqual(403, response.data['status_code'])  # added by the custom exception handler

    def test_api_login_with_wrong_password__should_return_401(self):
        response = self.client.post(reverse('api-login'), {'username': 'ivan', 'password': 'wrong'})

        self.assertEqual(status.HTTP_401_UNAUTHORIZED, response.status_code)


class HikeApiTests(APITestCase):
    def setUp(self):
        self.organizer = create_user('ivan')
        self.hike = create_hike(self.organizer, create_trail(self.organizer))

    def test_upcoming_hikes__should_contain_hike(self):
        response = self.client.get(reverse('api-upcoming-hikes'))

        self.assertEqual(self.hike.title, response.data[0]['title'])

    def test_join_hike_twice__should_return_409(self):
        self.client.force_authenticate(create_user('maria'))
        url = reverse('api-hike-membership', kwargs={'pk': self.hike.pk})

        first = self.client.post(url)
        second = self.client.post(url)

        self.assertEqual(status.HTTP_200_OK, first.status_code)
        self.assertEqual(status.HTTP_409_CONFLICT, second.status_code)
