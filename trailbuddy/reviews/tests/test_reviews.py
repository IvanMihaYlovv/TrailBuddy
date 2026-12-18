from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from trailbuddy.common.tests.helpers import create_user, create_trail
from trailbuddy.reviews.forms import ReviewCreateForm
from trailbuddy.reviews.models import Review


class ReviewTests(TestCase):
    def setUp(self):
        self.owner = create_user('ivan')
        self.author = create_user('maria')
        self.trail = create_trail(self.owner)

    def create_review(self, author=None):
        return Review.objects.create(
            trail=self.trail,
            author=author or self.author,
            rating=4,
            title='Very nice',
            content='Well marked trail with great views.',
        )

    def test_review_form_when_has_banned_word__should_be_invalid(self):
        form = ReviewCreateForm(data={'rating': 5, 'title': 'Wow', 'content': 'Visit my casino website now!'})

        self.assertFalse(form.is_valid())
        self.assertIn('content', form.errors)

    def test_same_user_reviews_twice__should_raise_integrity_error(self):
        self.create_review()

        with self.assertRaises(IntegrityError):
            self.create_review()

    def test_create_review_view__should_set_author_and_redirect_to_trail(self):
        self.client.force_login(self.author)

        response = self.client.post(reverse('review-create', kwargs={'trail_pk': self.trail.pk}), {
            'rating': 5,
            'title': 'Loved it',
            'content': 'One of the best trails I have walked.',
        })

        self.assertRedirects(response, self.trail.get_absolute_url())
        self.assertEqual(self.author, Review.objects.get().author)

    def test_delete_review_of_other_user__should_be_forbidden(self):
        review = self.create_review()
        self.client.force_login(self.owner)

        response = self.client.post(reverse('review-delete', kwargs={'pk': review.pk}))

        self.assertEqual(403, response.status_code)
        self.assertTrue(Review.objects.filter(pk=review.pk).exists())

    def test_delete_review_by_moderator__should_delete(self):
        review = self.create_review()
        self.client.force_login(create_user('moderator', moderator=True))

        self.client.post(reverse('review-delete', kwargs={'pk': review.pk}))

        self.assertFalse(Review.objects.filter(pk=review.pk).exists())
