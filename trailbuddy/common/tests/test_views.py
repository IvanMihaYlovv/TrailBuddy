from django.test import TestCase
from django.urls import reverse


class CommonViewsTests(TestCase):
    def test_home_page__should_render_home_template(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(200, response.status_code)
        self.assertTemplateUsed(response, 'common/home.html')

    def test_unknown_url__should_return_custom_404_page(self):
        response = self.client.get('/this-page-does-not-exist/')

        self.assertEqual(404, response.status_code)
        self.assertTemplateUsed(response, '404.html')
