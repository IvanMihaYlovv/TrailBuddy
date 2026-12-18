from django.utils import timezone

from trailbuddy.accounts.models import Profile


class LastActivityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # save when the user was last active (shown on the profile page)
        if request.user.is_authenticated:
            Profile.objects.filter(user=request.user).update(last_activity=timezone.now())

        return response
