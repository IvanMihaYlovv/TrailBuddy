import time

from django.utils import timezone

from trailbuddy.accounts.models import Profile


class LastActivityMiddleware:
    """
    Saves when an authenticated user was last active.
    To avoid writing to the database on every request, it updates at most once per 5 minutes.
    """
    UPDATE_INTERVAL_SECONDS = 5 * 60
    SESSION_KEY = 'last_activity_saved'

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        user = getattr(request, 'user', None)

        if user and user.is_authenticated:
            last_saved = request.session.get(self.SESSION_KEY, 0)
            now = time.time()

            if now - last_saved > self.UPDATE_INTERVAL_SECONDS:
                Profile.objects.filter(pk=user.pk).update(last_activity=timezone.now())
                request.session[self.SESSION_KEY] = now

        return response
