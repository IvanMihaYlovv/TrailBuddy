from django.urls import path, include

from trailbuddy.trails import views

urlpatterns = [
    path('', views.TrailListView.as_view(), name='trail-list'),
    path('mine/', views.MyTrailsView.as_view(), name='my-trails'),
    path('add/', views.TrailCreateView.as_view(), name='trail-create'),
    path('regions/', views.RegionListView.as_view(), name='region-list'),
    path('regions/<slug:slug>/', views.RegionDetailsView.as_view(), name='region-details'),
    path('<int:pk>/', include([
        path('', views.TrailDetailsView.as_view(), name='trail-details'),
        path('edit/', views.TrailEditView.as_view(), name='trail-edit'),
        path('delete/', views.TrailDeleteView.as_view(), name='trail-delete'),
        path('favourite/', views.ToggleFavouriteTrailView.as_view(), name='trail-favourite'),
    ])),
]
