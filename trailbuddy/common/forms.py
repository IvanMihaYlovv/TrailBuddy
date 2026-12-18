from django import forms

from trailbuddy.common.mixins import PlaceholderMixin
from trailbuddy.common.validators import OnlyLettersValidator


class ContactForm(PlaceholderMixin, forms.Form):
    placeholders = {
        'name': 'Your name',
        'email': 'your.email@example.com',
        'subject': 'What is it about?',
        'message': 'Write your message here...',
    }

    name = forms.CharField(
        max_length=50,
        min_length=2,
        validators=[OnlyLettersValidator()],
        error_messages={
            'required': 'Please tell us your name.',
        },
    )

    email = forms.EmailField(
        label='Email address',
        help_text='We will answer to this address.',
    )

    subject = forms.CharField(
        max_length=100,
        min_length=3,
    )

    message = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 5}),
        min_length=20,
        max_length=2000,
        error_messages={
            'min_length': 'The message is too short - please write at least 20 characters.',
        },
    )
