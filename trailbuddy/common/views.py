from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Avg, Count
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import TemplateView, FormView

from trailbuddy.common.forms import ContactForm
from trailbuddy.common.session_utils import RecentlyViewedTrails
from trailbuddy.common.tasks import send_contact_message
from trailbuddy.hikes.models import Hike
from trailbuddy.reviews.models import Review
from trailbuddy.trails.models import Trail, Region

UserModel = get_user_model()


class HomeView(TemplateView):
    template_name = 'common/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        trails = Trail.objects.select_related('region').annotate(avg_rating=Avg('reviews__rating'))

        context['latest_trails'] = trails[:3]
        context['top_trails'] = trails.filter(avg_rating__isnull=False).order_by('-avg_rating')[:3]
        context['upcoming_hikes'] = Hike.objects.upcoming().select_related('trail')[:4]
        context['stats'] = {
            'trails': Trail.objects.count(),
            'regions': Region.objects.count(),
            'hikes': Hike.objects.upcoming().count(),
            'hikers': UserModel.objects.filter(is_active=True).count(),
        }

        recent_ids = RecentlyViewedTrails(self.request).get_ids()
        recent_trails = Trail.objects.in_bulk(recent_ids)
        context['recent_trails'] = [recent_trails[pk] for pk in recent_ids if pk in recent_trails]

        return context


class AboutView(TemplateView):
    template_name = 'common/about.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['latest_reviews'] = Review.objects.select_related('author', 'trail')[:3]
        context['regions'] = Region.objects.annotate(trails_count=Count('trails'))
        return context


class ContactView(FormView):
    template_name = 'common/contact.html'
    form_class = ContactForm
    success_url = reverse_lazy('home')

    def get_initial(self):
        initial = super().get_initial()

        if self.request.user.is_authenticated:
            initial['email'] = self.request.user.email

        return initial

    def form_valid(self, form):
        send_contact_message.delay(**form.cleaned_data)
        messages.success(self.request, 'Thank you! Your message was sent to our team.')
        return super().form_valid(form)


def page_not_found(request, exception):
    return render(request, '404.html', status=404)


def server_error(request):
    return render(request, '500.html', status=500)


def permission_denied(request, exception):
    return render(request, '403.html', status=403)
