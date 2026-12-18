from django import forms
from django.utils import timezone

from trailbuddy.common.mixins import PlaceholderMixin, DisabledFieldsMixin
from trailbuddy.hikes.models import Hike


class HikeBaseForm(PlaceholderMixin, forms.ModelForm):
    placeholders = {
        'title': 'e.g. Sunrise on Vihren',
        'meeting_point': 'e.g. Bansko bus station, 06:00',
        'description': 'What should the participants bring? Pace, breaks, transport...',
    }

    class Meta:
        model = Hike
        fields = ('title', 'trail', 'start_datetime', 'meeting_point', 'max_participants', 'description')
        widgets = {
            'start_datetime': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'description': forms.Textarea(attrs={'rows': 4}),
        }
        labels = {
            'start_datetime': 'Start date and time',
            'max_participants': 'Maximum participants',
        }
        help_texts = {
            'max_participants': 'Between 2 and 50 people (you are not counted).',
        }
        error_messages = {
            'start_datetime': {
                'required': 'Please choose when the hike starts.',
                'invalid': 'Please enter a valid date and time.',
            },
        }


class HikeCreateForm(HikeBaseForm):
    def clean_start_datetime(self):
        start_datetime = self.cleaned_data['start_datetime']

        if start_datetime < timezone.now():
            raise forms.ValidationError('The hike cannot start in the past.')

        return start_datetime


class HikeEditForm(DisabledFieldsMixin, HikeBaseForm):
    disabled_fields = ('trail', )

    class Meta(HikeBaseForm.Meta):
        fields = HikeBaseForm.Meta.fields + ('status', )
        help_texts = {
            **HikeBaseForm.Meta.help_texts,
            'trail': 'Create a new hike if you want to go on another trail.',
            'status': 'Cancelling the hike will notify all participants by email.',
        }

    def clean_max_participants(self):
        max_participants = self.cleaned_data['max_participants']
        joined = self.instance.participants.count()

        if max_participants < joined:
            raise forms.ValidationError(
                f'{joined} people have already joined. The limit cannot be lower than that.'
            )

        return max_participants


class HikeDeleteForm(DisabledFieldsMixin, HikeBaseForm):
    disabled_fields = '__all__'

    class Meta(HikeBaseForm.Meta):
        fields = ('title', 'trail', 'start_datetime', 'meeting_point')
