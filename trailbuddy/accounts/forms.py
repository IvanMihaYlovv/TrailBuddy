from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, UserChangeForm, AuthenticationForm
from django.utils import timezone

from trailbuddy.accounts.models import Profile
from trailbuddy.common.mixins import PlaceholderMixin, DisabledFieldsMixin

UserModel = get_user_model()


class AppUserCreationForm(PlaceholderMixin, UserCreationForm):
    placeholders = {
        'username': 'Choose a username',
        'email': 'your.email@example.com',
        'password1': 'Password',
        'password2': 'Repeat the password',
    }

    class Meta(UserCreationForm.Meta):
        model = UserModel
        fields = ('username', 'email')
        labels = {
            'email': 'Email address',
        }
        help_texts = {
            'username': 'Up to 150 characters. Letters, digits and @/./+/-/_ only.',
            'email': 'We will send you a welcome email and hike reminders here.',
        }
        error_messages = {
            'username': {
                'unique': 'This username is already taken. Please choose another one.',
            },
        }

    def clean_email(self):
        email = self.cleaned_data['email'].lower()

        if UserModel.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('A user with this email already exists.')

        return email


class AppUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = UserModel
        fields = '__all__'


class AppUserLoginForm(PlaceholderMixin, AuthenticationForm):
    placeholders = {
        'username': 'Username',
        'password': 'Password',
    }

    error_messages = {
        'invalid_login': 'Wrong username or password. Please try again.',
        'inactive': 'This account is inactive.',
    }


class ProfileBaseForm(PlaceholderMixin, forms.ModelForm):
    class Meta:
        model = Profile
        exclude = ('user', 'favourite_trails', 'last_activity')


class ProfileEditForm(ProfileBaseForm):
    placeholders = {
        'first_name': 'First name',
        'last_name': 'Last name',
        'bio': 'A few words about you and the mountains you love...',
        'city': 'e.g. Sofia',
    }

    username = forms.CharField(
        disabled=True,
        required=False,
        label='Username',
        help_text='The username cannot be changed.',
    )

    class Meta(ProfileBaseForm.Meta):
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'bio': forms.Textarea(attrs={'rows': 4}),
            'profile_picture': forms.ClearableFileInput(),
        }
        labels = {
            'bio': 'About me',
            'city': 'Home city',
            'experience_level': 'Hiking experience',
        }
        help_texts = {
            'profile_picture': 'JPG or PNG, max 5MB.',
        }

    field_order = ('username', 'first_name', 'last_name', 'date_of_birth', 'city',
                   'experience_level', 'bio', 'profile_picture')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].initial = self.instance.user.username

    def clean_date_of_birth(self):
        date_of_birth = self.cleaned_data.get('date_of_birth')

        if date_of_birth and date_of_birth > timezone.now().date():
            raise forms.ValidationError('The date of birth cannot be in the future.')

        return date_of_birth


class ProfileDeleteForm(DisabledFieldsMixin, ProfileBaseForm):
    disabled_fields = '__all__'

    class Meta(ProfileBaseForm.Meta):
        fields = ('first_name', 'last_name', 'city')
        exclude = None
