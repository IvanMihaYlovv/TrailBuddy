from django import forms

from trailbuddy.common.mixins import PlaceholderMixin, DisabledFieldsMixin
from trailbuddy.reviews.models import Review

RATING_CHOICES = [(i, f'{i} - {"★" * i}') for i in range(5, 0, -1)]


class ReviewBaseForm(PlaceholderMixin, forms.ModelForm):
    placeholders = {
        'title': 'Short summary, e.g. "Amazing views, steep end"',
        'content': 'How was the trail? Was it well marked? Any tips for others?',
    }

    rating = forms.TypedChoiceField(
        choices=RATING_CHOICES,
        coerce=int,
        label='Your rating',
    )

    class Meta:
        model = Review
        fields = ('rating', 'title', 'content')
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
        }
        labels = {
            'title': 'Review title',
            'content': 'Your experience',
        }
        error_messages = {
            'content': {
                'min_length': 'Please write at least %(limit_value)d characters.',
            },
        }

    def clean_content(self):
        content = self.cleaned_data['content']
        banned_words = ('spam', 'casino')

        if any(word in content.lower() for word in banned_words):
            raise forms.ValidationError('Your review contains words that are not allowed.')

        return content


class ReviewCreateForm(ReviewBaseForm):
    pass


class ReviewEditForm(ReviewBaseForm):
    trail_name = forms.CharField(
        label='Trail',
        required=False,
        disabled=True,
    )

    field_order = ('trail_name', 'rating', 'title', 'content')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['trail_name'].initial = self.instance.trail.name


class ReviewDeleteForm(DisabledFieldsMixin, ReviewBaseForm):
    disabled_fields = '__all__'
