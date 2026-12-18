from django.urls import path, include

from trailbuddy.hikes import views

urlpatterns = [
    path('', views.HikeListView.as_view(), name='hike-list'),
    path('mine/', views.MyHikesView.as_view(), name='my-hikes'),
    path('add/', views.HikeCreateView.as_view(), name='hike-create'),
    path('<int:pk>/', include([
        path('', views.HikeDetailsView.as_view(), name='hike-details'),
        path('edit/', views.HikeEditView.as_view(), name='hike-edit'),
        path('delete/', views.HikeDeleteView.as_view(), name='hike-delete'),
        path('join/', views.JoinHikeView.as_view(), name='hike-join'),
        path('leave/', views.LeaveHikeView.as_view(), name='hike-leave'),
    ])),
]
