from django.test import TestCase

from trailbuddy.common.templatetags.trail_tags import stars, hours_display, difficulty_badge


class TrailTagsTests(TestCase):
    def test_stars_when_rating_is_decimal__should_round(self):
        self.assertEqual('★★★★☆', stars(3.6))

    def test_stars_when_rating_is_none__should_return_empty_stars(self):
        self.assertEqual('☆☆☆☆☆', stars(None))

    def test_hours_display_when_has_minutes__should_show_hours_and_minutes(self):
        self.assertEqual('5 h 30 min', hours_display(5.5))

    def test_hours_display_when_less_than_hour__should_show_only_minutes(self):
        self.assertEqual('30 min', hours_display(0.5))

    def test_difficulty_badge_when_value_is_unsafe__should_escape_it(self):
        result = difficulty_badge('<script>')

        self.assertNotIn('<script>', result)
