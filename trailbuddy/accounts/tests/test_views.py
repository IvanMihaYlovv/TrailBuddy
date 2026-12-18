from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

UserModel = get_user_model()


class RegisterViewTests(TestCase):
    def test_register_when_valid_data__should_create_user_login_and_redirect(self):
        response = self.client.post(reverse('register'), {
            'username': 'maria',
            'email': 'maria@example.com',
            'password1': 'Mountain!2026',
            'password2': 'Mountain!2026',
        })

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(UserModel.objects.filter(username='maria').exists())
        self.assertIn('_auth_user_id', self.client.session)

    def test_register_when_email_exists__should_show_error(self):
        UserModel.objects.create_user('ivan', 'maria@example.com', 'StrongPass123!')

        response = self.client.post(reverse('register'), {
            'username': 'maria',
            'email': 'MARIA@example.com',
            'password1': 'Mountain!2026',
            'password2': 'Mountain!2026',
        })

        self.assertEqual(200, response.status_code)
        self.assertIn('email', response.context['form'].errors)

    def test_register_page_when_logged_in__should_redirect_home(self):
        user = UserModel.objects.create_user('ivan', 'ivan@example.com', 'StrongPass123!')
        self.client.force_login(user)

        response = self.client.get(reverse('register'))

        self.assertRedirects(response, reverse('home'))


class ProfileViewsTests(TestCase):
    def setUp(self):
        self.user = UserModel.objects.create_user('ivan', 'ivan@example.com', 'StrongPass123!')
        self.other_user = UserModel.objects.create_user('georgi', 'georgi@example.com', 'StrongPass123!')

    def test_profile_details__should_be_public(self):
        response = self.client.get(reverse('profile-details', kwargs={'pk': self.user.pk}))

        self.assertEqual(200, response.status_code)
        self.assertEqual(self.user, response.context['profile_user'])

    def test_edit_profile_of_other_user__should_be_forbidden(self):
        self.client.force_login(self.other_user)

        response = self.client.get(reverse('profile-edit', kwargs={'pk': self.user.pk}))

        self.assertEqual(403, response.status_code)

    def test_edit_own_profile__should_save_and_redirect(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('profile-edit', kwargs={'pk': self.user.pk}), {
            'first_name': 'Ivan',
            'last_name': 'Petrov',
            'city': 'Sofia',
            'bio': '',
            'experience_level': 'advanced',
            'username': 'hacked',
        })

        self.user.refresh_from_db()
        self.assertRedirects(response, reverse('profile-details', kwargs={'pk': self.user.pk}))
        self.assertEqual('Ivan', self.user.profile.first_name)
        self.assertEqual('ivan', self.user.username)  # the disabled field is ignored

    def test_delete_own_profile__should_delete_user(self):
        self.client.force_login(self.user)

        self.client.post(reverse('profile-delete', kwargs={'pk': self.user.pk}))

        self.assertFalse(UserModel.objects.filter(pk=self.user.pk).exists())
