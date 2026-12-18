from django import forms

from trailbuddy.common.mixins import PlaceholderMixin, DisabledFieldsMixin
from trailbuddy.trails.choices import DifficultyChoices, TrailSortChoices
from trailbuddy.trails.models import Trail, Region, Tag


class TrailBaseForm(PlaceholderMixin, forms.ModelForm):
    placeholders = {
        'name': 'e.g. Musala Peak via Yastrebets',
        'description': 'Describe the route, the views, water sources...',
        'length_km': 'e.g. 12.5',
        'elevation_gain': 'Meters, e.g. 850',
        'duration_hours': 'e.g. 5.5',
        'start_point': 'e.g. Borovets, Yastrebets lift',
    }

    class Meta:
        model = Trail
        exclude = ('owner', 'created_at', 'updated_at')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'tags': forms.CheckboxSelectMultiple(),
        }
        labels = {
            'name': 'Trail name',
            'length_km': 'Length (km)',
            'elevation_gain': 'Elevation gain (m)',
            'duration_hours': 'Duration (hours)',
            'start_point': 'Starting point',
        }
        help_texts = {
            'photo': 'Optional. JPG or PNG, max 5MB.',
            'tags': 'Choose all that fit the trail.',
        }
        error_messages = {
            'name': {
                'required': 'Please give the trail a name.',
            },
            'length_km': {
                'invalid': 'Please enter a valid number of kilometers.',
            },
        }

    def clean_name(self):
        return self.cleaned_data['name'].strip().title()

    def clean(self):
        cleaned_data = super().clean()
        length_km = cleaned_data.get('length_km')
        duration_hours = cleaned_data.get('duration_hours')

        # nobody walks more than 10 km per hour on a mountain trail
        if length_km and duration_hours and length_km / duration_hours > 10:
            raise forms.ValidationError(
                'The duration looks too short for this length. Please check the values.'
            )

        name = cleaned_data.get('name')
        region = cleaned_data.get('region')

        if name and region:
            same_trails = Trail.objects.filter(name__iexact=name, region=region).exclude(pk=self.instance.pk)

            if same_trails.exists():
                self.add_error('name', 'A trail with this name already exists in this region.')

        return cleaned_data


class TrailCreateForm(TrailBaseForm):
    pass


class TrailEditForm(DisabledFieldsMixin, TrailBaseForm):
    disabled_fields = ('region', )

    class Meta(TrailBaseForm.Meta):
        help_texts = {
            **TrailBaseForm.Meta.help_texts,
            'region': 'The region cannot be changed after the trail is created.',
        }


class TrailDeleteForm(DisabledFieldsMixin, TrailBaseForm):
    disabled_fields = '__all__'

    class Meta(TrailBaseForm.Meta):
        fields = ('name', 'region', 'difficulty', 'length_km')
        exclude = None


class TrailFilterForm(PlaceholderMixin, forms.Form):
    placeholders = {
        'query': 'Search by name or starting point...',
    }

    query = forms.CharField(
        max_length=100,
        required=False,
        label='Search',
    )

    region = forms.ModelChoiceField(
        queryset=Region.objects.all(),
        required=False,
        empty_label='All regions',
    )

    difficulty = forms.ChoiceField(
        choices=[('', 'Any difficulty')] + DifficultyChoices.choices,
        required=False,
    )

    tag = forms.ModelChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        empty_label='Any tag',
    )

    max_length = forms.DecimalField(
        min_value=0,
        required=False,
        label='Max length (km)',
    )

    sort = forms.ChoiceField(
        choices=TrailSortChoices.choices,
        required=False,
        label='Sort by',
    )
