from django.test import TestCase

from trailbuddy.common.templatetags.trail_tags import stars, hours_display


class TrailTagsTests(TestCase):
    def test_stars_when_rating_is_decimal__should_round(self):
        self.assertEqual('★★★★☆', stars(3.6))

    def test_hours_display_when_has_minutes__should_show_hours_and_minutes(self):
        self.assertEqual('5 h 30 min', hours_display(5.5))
