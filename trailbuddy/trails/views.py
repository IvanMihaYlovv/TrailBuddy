from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.utils import timezone
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from trailbuddy.common.mixins import OwnerOrModeratorRequiredMixin, SuccessMessageOnDeleteMixin
from trailbuddy.reviews.forms import ReviewCreateForm
from trailbuddy.trails.choices import TrailSortChoices
from trailbuddy.trails.forms import TrailCreateForm, TrailEditForm, TrailDeleteForm, TrailFilterForm
from trailbuddy.trails.models import Trail, Region


class TrailQuerySetMixin:
    def get_queryset(self):
        return Trail.objects.select_related('region', 'owner').prefetch_related('tags').annotate(
            avg_rating=Avg('reviews__rating'),
            reviews_count=Count('reviews', distinct=True),
        )


class TrailListView(TrailQuerySetMixin, ListView):
    model = Trail
    template_name = 'trails/trail-list.html'
    context_object_name = 'trails'
    paginate_by = 6

    def get_queryset(self):
        queryset = super().get_queryset()
        self.filter_form = TrailFilterForm(self.request.GET or None)

        if self.filter_form.is_valid():
            data = self.filter_form.cleaned_data

            if data['query']:
                queryset = queryset.filter(
                    Q(name__icontains=data['query']) | Q(start_point__icontains=data['query'])
                )

            if data['region']:
                queryset = queryset.filter(region=data['region'])

            if data['difficulty']:
                queryset = queryset.filter(difficulty=data['difficulty'])

            if data['tag']:
                queryset = queryset.filter(tags=data['tag'])

            if data['max_length']:
                queryset = queryset.filter(length_km__lte=data['max_length'])

            if data['sort'] in TrailSortChoices.values:
                queryset = queryset.order_by(data['sort'], 'name')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = self.filter_form

        # keep the filters when going to another page
        query_params = self.request.GET.copy()
        query_params.pop('page', None)
        context['query_string'] = query_params.urlencode()

        return context


class MyTrailsView(LoginRequiredMixin, TrailListView):
    template_name = 'trails/my-trails.html'

    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)


class TrailDetailsView(TrailQuerySetMixin, DetailView):
    model = Trail
    template_name = 'trails/trail-details.html'
    context_object_name = 'trail'

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)

        # remember the last 4 viewed trails in the session
        recent_ids = request.session.get('recently_viewed_trails', [])

        if self.object.pk in recent_ids:
            recent_ids.remove(self.object.pk)

        recent_ids.insert(0, self.object.pk)
        request.session['recently_viewed_trails'] = recent_ids[:4]

        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        trail = self.object
        user = self.request.user

        context['reviews'] = trail.reviews.select_related('author')
        context['upcoming_hikes'] = trail.hikes.filter(status='planned', start_datetime__gte=timezone.now())
        context['can_manage'] = trail.can_be_managed_by(user)

        if user.is_authenticated:
            context['is_favourite'] = user.profile.favourite_trails.filter(pk=trail.pk).exists()
            context['has_reviewed'] = trail.reviews.filter(author=user).exists()

            if not context['has_reviewed']:
                context['review_form'] = ReviewCreateForm()

        return context


class TrailCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Trail
    form_class = TrailCreateForm
    template_name = 'trails/trail-create.html'
    permission_required = 'trails.add_trail'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, 'The trail was added successfully.')
        return super().form_valid(form)


class TrailEditView(OwnerOrModeratorRequiredMixin, UpdateView):
    model = Trail
    form_class = TrailEditForm
    template_name = 'trails/trail-edit.html'

    def form_valid(self, form):
        messages.success(self.request, 'The trail was updated.')
        return super().form_valid(form)


class TrailDeleteView(OwnerOrModeratorRequiredMixin, SuccessMessageOnDeleteMixin, DeleteView):
    model = Trail
    form_class = TrailDeleteForm
    template_name = 'trails/trail-delete.html'
    success_url = reverse_lazy('trail-list')
    success_message = 'The trail was deleted.'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs


class ToggleFavouriteTrailView(LoginRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        trail = get_object_or_404(Trail, pk=pk)
        favourites = request.user.profile.favourite_trails

        if favourites.filter(pk=trail.pk).exists():
            favourites.remove(trail)
            messages.info(request, f'"{trail.name}" was removed from your favourites.')
        else:
            favourites.add(trail)
            messages.success(request, f'"{trail.name}" was added to your favourites.')

        return redirect(reverse('trail-details', kwargs={'pk': trail.pk}))


class RegionListView(ListView):
    model = Region
    template_name = 'trails/region-list.html'
    context_object_name = 'regions'

    def get_queryset(self):
        return Region.objects.annotate(trails_count=Count('trails')).order_by('-trails_count', 'name')


class RegionDetailsView(DetailView):
    model = Region
    template_name = 'trails/region-details.html'
    context_object_name = 'region'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['trails'] = self.object.trails.select_related('owner').annotate(
            avg_rating=Avg('reviews__rating'),
        )
        return context
