from django.core.exceptions import ValidationError
from django.test import TestCase

from trailbuddy.common.tests.helpers import create_user, create_trail
from trailbuddy.reviews.models import Review
from trailbuddy.trails.forms import TrailCreateForm, TrailEditForm
from trailbuddy.trails.models import Region


class TrailModelTests(TestCase):
    def setUp(self):
        self.owner = create_user('ivan')
        self.trail = create_trail(self.owner)

    def test_average_rating_when_no_reviews__should_return_zero(self):
        self.assertEqual(0, self.trail.average_rating())

    def test_average_rating_when_has_reviews__should_return_average(self):
        other = create_user('maria')
        Review.objects.create(trail=self.trail, author=self.owner, rating=5, title='Great', content='Really great trail!')
        Review.objects.create(trail=self.trail, author=other, rating=4, title='Good', content='Good but crowded.')

        self.assertEqual(4.5, self.trail.average_rating())

    def test_full_clean_when_negative_length__should_raise(self):
        self.trail.length_km = -5

        with self.assertRaises(ValidationError):
            self.trail.full_clean()

    def test_can_be_managed_by_moderator__should_return_true(self):
        moderator = create_user('moderator', moderator=True)

        self.assertTrue(self.trail.can_be_managed_by(moderator))

    def test_can_be_managed_by_other_hiker__should_return_false(self):
        other = create_user('maria')

        self.assertFalse(self.trail.can_be_managed_by(other))

    def test_region_save__should_create_slug(self):
        region = Region.objects.create(name='Strandzha Mountain')

        self.assertEqual('strandzha-mountain', region.slug)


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

    def test_trail_form_when_valid__should_be_valid_and_title_the_name(self):
        form = TrailCreateForm(data=self.valid_data)

        self.assertTrue(form.is_valid())
        self.assertEqual('Seven Rila Lakes', form.cleaned_data['name'])

    def test_trail_form_when_duration_too_short__should_be_invalid(self):
        self.valid_data['duration_hours'] = '0.2'

        form = TrailCreateForm(data=self.valid_data)

        self.assertFalse(form.is_valid())
        self.assertIn('__all__', form.errors)

    def test_trail_form_when_same_name_in_region__should_be_invalid(self):
        create_trail(create_user('ivan'), name='Seven Rila Lakes', region=self.region)

        form = TrailCreateForm(data=self.valid_data)

        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)

    def test_trail_edit_form__region_should_be_disabled(self):
        form = TrailEditForm()

        self.assertTrue(form.fields['region'].disabled)
