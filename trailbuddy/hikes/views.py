from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from trailbuddy.common.mixins import OwnerOrModeratorRequiredMixin, SuccessMessageOnDeleteMixin
from trailbuddy.hikes.choices import HikeStatusChoices
from trailbuddy.hikes.forms import HikeCreateForm, HikeEditForm, HikeDeleteForm
from trailbuddy.hikes.models import Hike
from trailbuddy.hikes.services import HikeMembershipService, HikeMembershipError
from trailbuddy.hikes.tasks import notify_participants_hike_cancelled
from trailbuddy.trails.models import Trail


class HikeQuerySetMixin:
    def get_queryset(self):
        return Hike.objects.select_related('trail', 'trail__region', 'organizer').annotate(
            participants_count=Count('participants', distinct=True),
        )


class HikeListView(HikeQuerySetMixin, ListView):
    model = Hike
    template_name = 'hikes/hike-list.html'
    context_object_name = 'hikes'
    paginate_by = 8

    def get_show(self):
        show = self.request.GET.get('show', 'upcoming')
        return show if show in ('upcoming', 'past') else 'upcoming'

    def get_queryset(self):
        queryset = super().get_queryset()

        if self.get_show() == 'past':
            return queryset.past().order_by('-start_datetime')

        return queryset.upcoming()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['show'] = self.get_show()
        return context


class MyHikesView(LoginRequiredMixin, HikeQuerySetMixin, ListView):
    template_name = 'hikes/my-hikes.html'
    context_object_name = 'hikes'

    def get_queryset(self):
        user = self.request.user
        return super().get_queryset().filter(
            Q(organizer=user) | Q(participants=user)
        ).distinct().order_by('-start_datetime')


class HikeDetailsView(HikeQuerySetMixin, DetailView):
    model = Hike
    template_name = 'hikes/hike-details.html'
    context_object_name = 'hike'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        hike = self.object

        context['participants'] = hike.participants.select_related('profile')
        context['can_manage'] = hike.can_be_managed_by(user)
        context['can_join'] = hike.can_join(user)
        context['is_participant'] = hike.is_participant(user)

        return context


class HikeCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Hike
    form_class = HikeCreateForm
    template_name = 'hikes/hike-create.html'
    permission_required = 'hikes.add_hike'

    def get_initial(self):
        initial = super().get_initial()
        trail_pk = self.request.GET.get('trail')

        if trail_pk and trail_pk.isdigit():
            initial['trail'] = Trail.objects.filter(pk=trail_pk).first()

        return initial

    def form_valid(self, form):
        form.instance.organizer = self.request.user
        messages.success(self.request, 'Your hike was created. Now invite some friends!')
        return super().form_valid(form)


class HikeEditView(OwnerOrModeratorRequiredMixin, UpdateView):
    model = Hike
    form_class = HikeEditForm
    template_name = 'hikes/hike-edit.html'

    def form_valid(self, form):
        was_cancelled = 'status' in form.changed_data and form.cleaned_data['status'] == HikeStatusChoices.CANCELLED
        response = super().form_valid(form)

        if was_cancelled:
            notify_participants_hike_cancelled.delay(self.object.pk)
            messages.warning(self.request, 'The hike was cancelled and the participants will be notified.')
        else:
            messages.success(self.request, 'The hike was updated.')

        return response


class HikeDeleteView(OwnerOrModeratorRequiredMixin, SuccessMessageOnDeleteMixin, DeleteView):
    model = Hike
    form_class = HikeDeleteForm
    template_name = 'hikes/hike-delete.html'
    success_url = reverse_lazy('hike-list')
    success_message = 'The hike was deleted.'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs


class HikeMembershipView(LoginRequiredMixin, View):
    http_method_names = ['post']
    action = None

    def post(self, request, pk):
        hike = get_object_or_404(Hike, pk=pk)
        service = HikeMembershipService(hike, request.user)

        try:
            if self.action == 'join':
                service.join()
                messages.success(request, f'You joined "{hike.title}". Have fun!')
            else:
                service.leave()
                messages.info(request, f'You left "{hike.title}".')
        except HikeMembershipError as e:
            messages.error(request, str(e))

        return redirect(hike.get_absolute_url())


class JoinHikeView(HikeMembershipView):
    action = 'join'


class LeaveHikeView(HikeMembershipView):
    action = 'leave'
