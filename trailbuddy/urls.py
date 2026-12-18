from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include, re_path
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('trailbuddy.common.urls')),
    path('accounts/', include('trailbuddy.accounts.urls')),
    path('trails/', include('trailbuddy.trails.urls')),
    path('hikes/', include('trailbuddy.hikes.urls')),
    path('reviews/', include('trailbuddy.reviews.urls')),
    path('api/', include('trailbuddy.api.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# static() works only with DEBUG=True. On a small deployment without a separate file server
# the uploaded media files are served by Django itself (SERVE_MEDIA=True in the .env file).
if not settings.DEBUG and settings.SERVE_MEDIA:
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    ]

handler403 = 'trailbuddy.common.views.permission_denied'
handler404 = 'trailbuddy.common.views.page_not_found'
handler500 = 'trailbuddy.common.views.server_error'

admin.site.site_header = 'TrailBuddy Administration'
admin.site.site_title = 'TrailBuddy Admin'
