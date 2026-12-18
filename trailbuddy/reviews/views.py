from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import CreateView, UpdateView, DeleteView, ListView

from trailbuddy.common.mixins import OwnerOrModeratorRequiredMixin, SuccessMessageOnDeleteMixin
from trailbuddy.reviews.forms import ReviewCreateForm, ReviewEditForm, ReviewDeleteForm
from trailbuddy.reviews.models import Review
from trailbuddy.trails.models import Trail


class ReviewCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Review
    form_class = ReviewCreateForm
    template_name = 'reviews/review-create.html'
    permission_required = 'reviews.add_review'

    def dispatch(self, request, *args, **kwargs):
        self.trail = get_object_or_404(Trail, pk=kwargs['trail_pk'])

        if request.user.is_authenticated and self.trail.reviews.filter(author=request.user).exists():
            messages.warning(request, 'You have already reviewed this trail. You can edit your review instead.')
            return redirect(self.trail.get_absolute_url())

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['trail'] = self.trail
        return context

    def form_valid(self, form):
        form.instance.trail = self.trail
        form.instance.author = self.request.user
        messages.success(self.request, 'Thank you for your review!')
        return super().form_valid(form)


class ReviewEditView(OwnerOrModeratorRequiredMixin, UpdateView):
    model = Review
    form_class = ReviewEditForm
    template_name = 'reviews/review-edit.html'

    def get_queryset(self):
        return Review.objects.select_related('trail')

    def form_valid(self, form):
        messages.success(self.request, 'Your review was updated.')
        return super().form_valid(form)


class ReviewDeleteView(OwnerOrModeratorRequiredMixin, SuccessMessageOnDeleteMixin, DeleteView):
    model = Review
    form_class = ReviewDeleteForm
    template_name = 'reviews/review-delete.html'
    success_message = 'The review was deleted.'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs

    def get_success_url(self):
        return self.object.trail.get_absolute_url()


class MyReviewsView(LoginRequiredMixin, ListView):
    template_name = 'reviews/my-reviews.html'
    context_object_name = 'reviews'
    paginate_by = 10

    def get_queryset(self):
        return Review.objects.filter(author=self.request.user).select_related('trail', 'trail__region')
