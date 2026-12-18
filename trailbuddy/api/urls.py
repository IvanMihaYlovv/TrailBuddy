from django.urls import path

from trailbuddy.api import views

urlpatterns = [
    path('', views.ApiDocsView.as_view(), name='api-docs'),
    path('login/', views.ApiLoginView.as_view(), name='api-login'),
    path('regions/', views.RegionListApiView.as_view(), name='api-region-list'),
    path('trails/', views.TrailListCreateApiView.as_view(), name='api-trail-list'),
    path('trails/<int:pk>/', views.TrailDetailsApiView.as_view(), name='api-trail-details'),
    path('hikes/upcoming/', views.UpcomingHikesApiView.as_view(), name='api-upcoming-hikes'),
    path('hikes/<int:pk>/membership/', views.HikeMembershipApiView.as_view(), name='api-hike-membership'),
]
