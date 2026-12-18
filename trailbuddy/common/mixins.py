from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class DisabledFieldsMixin:
    """Makes the fields listed in disabled_fields read-only. Use '__all__' for every field."""
    disabled_fields = ()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name in self.fields:
            if self.disabled_fields == '__all__' or field_name in self.disabled_fields:
                self.fields[field_name].disabled = True
                self.fields[field_name].widget.attrs['readonly'] = 'readonly'


class PlaceholderMixin:
    """Adds the form-control class and the placeholders from the placeholders dict."""
    placeholders = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            widget_name = field.widget.__class__.__name__

            if widget_name in ('Select', 'SelectMultiple'):
                css_class = 'form-select'
            elif widget_name in ('CheckboxInput', 'CheckboxSelectMultiple'):
                css_class = 'form-check-input'
            else:
                css_class = 'form-control'

            field.widget.attrs.setdefault('class', css_class)

            if field_name in self.placeholders:
                field.widget.attrs['placeholder'] = self.placeholders[field_name]


class OwnerOrModeratorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Works with every model that has a can_be_managed_by(user) method (Trail, Hike, Review).
    Protects against parameter tampering - changing the pk in the URL is not enough.
    """
    permission_denied_message = 'You do not have permission to manage this object.'

    def test_func(self):
        obj = self.get_object()
        return obj.can_be_managed_by(self.request.user)


class SuccessMessageOnDeleteMixin:
    success_message = ''

    def form_valid(self, form):
        response = super().form_valid(form)

        if self.success_message:
            messages.success(self.request, self.success_message)

        return response
