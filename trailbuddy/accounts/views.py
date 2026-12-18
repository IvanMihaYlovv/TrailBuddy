from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.utils import timezone
from django.views.generic import CreateView, DetailView, UpdateView, DeleteView

from trailbuddy.accounts.forms import AppUserCreationForm, AppUserLoginForm, ProfileEditForm, ProfileDeleteForm
from trailbuddy.accounts.models import Profile
from trailbuddy.hikes.models import Hike

UserModel = get_user_model()


class AnonymousOnlyMixin:
    # logged in users should not see the register and login pages

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('home')

        return super().dispatch(request, *args, **kwargs)


class RegisterView(AnonymousOnlyMixin, CreateView):
    model = UserModel
    form_class = AppUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, f'Welcome to TrailBuddy, {self.object.username}!')
        return response


class AppUserLoginView(AnonymousOnlyMixin, LoginView):
    form_class = AppUserLoginForm
    template_name = 'accounts/login.html'

    def form_valid(self, form):
        messages.info(self.request, f'Hello again, {form.get_user().username}!')
        return super().form_valid(form)


class ProfileOwnerMixin(LoginRequiredMixin, UserPassesTestMixin):
    def get_object(self, queryset=None):
        return get_object_or_404(Profile.objects.select_related('user'), user__pk=self.kwargs['pk'])

    def test_func(self):
        return self.request.user.pk == self.kwargs['pk']


class ProfileDetailsView(DetailView):
    model = UserModel
    template_name = 'accounts/profile-details.html'
    context_object_name = 'profile_user'

    def get_queryset(self):
        return UserModel.objects.select_related('profile')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.object

        context['trails'] = user.trails.select_related('region')[:6]
        upcoming_hikes = Hike.objects.filter(
            status='planned',
            start_datetime__gte=timezone.now(),
        ).select_related('trail')

        context['organized_hikes'] = upcoming_hikes.filter(organizer=user)
        context['joined_hikes'] = upcoming_hikes.filter(participants=user)
        context['reviews_count'] = user.reviews.count()
        context['favourite_trails'] = user.profile.favourite_trails.select_related('region')
        context['is_own_profile'] = self.request.user.pk == user.pk

        return context


class ProfileEditView(ProfileOwnerMixin, UpdateView):
    form_class = ProfileEditForm
    template_name = 'accounts/profile-edit.html'

    def get_success_url(self):
        messages.success(self.request, 'Your profile was updated.')
        return reverse('profile-details', kwargs={'pk': self.object.pk})


class ProfileDeleteView(ProfileOwnerMixin, DeleteView):
    form_class = ProfileDeleteForm
    template_name = 'accounts/profile-delete.html'
    success_url = reverse_lazy('home')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs

    def form_valid(self, form):
        user = self.object.user
        user.delete()
        messages.info(self.request, 'Your account was deleted. We hope to see you again!')
        return redirect(self.success_url)
