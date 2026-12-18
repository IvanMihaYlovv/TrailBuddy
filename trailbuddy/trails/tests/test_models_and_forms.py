from django.test import TestCase

from trailbuddy.common.tests.helpers import create_user, create_trail
from trailbuddy.reviews.models import Review
from trailbuddy.trails.forms import TrailCreateForm
from trailbuddy.trails.models import Region


class TrailModelTests(TestCase):
    def setUp(self):
        self.owner = create_user('ivan')
        self.trail = create_trail(self.owner)

    def test_average_rating_when_has_reviews__should_return_average(self):
        other = create_user('maria')
        Review.objects.create(trail=self.trail, author=self.owner, rating=5, title='Great', content='Really great trail!')
        Review.objects.create(trail=self.trail, author=other, rating=4, title='Good', content='Good but crowded.')

        self.assertEqual(4.5, self.trail.average_rating())

    def test_can_be_managed_by_moderator__should_return_true(self):
        moderator = create_user('moderator', moderator=True)

        self.assertTrue(self.trail.can_be_managed_by(moderator))



class TrailFormTests(TestCase):
    def setUp(self):
        self.region = Region.objects.get(name='Rila')
        self.valid_data = {
            'name': 'seven rila lakes',
            'description': 'Circular route around the seven glacial lakes.',
            'region': self.region.pk,
            'difficulty': 'easy',
            'length_km': '8.5',
            'elevation_gain': '450',
            'duration_hours': '4',
            'start_point': 'Rila Lakes hut',
        }

    def test_trail_form_when_duration_too_short__should_be_invalid(self):
        self.valid_data['duration_hours'] = '0.2'

        form = TrailCreateForm(data=self.valid_data)

        self.assertFalse(form.is_valid())
        self.assertIn('__all__', form.errors)
