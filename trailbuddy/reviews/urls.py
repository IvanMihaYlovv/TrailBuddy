from django.urls import path

from trailbuddy.reviews import views

urlpatterns = [
    path('mine/', views.MyReviewsView.as_view(), name='my-reviews'),
    path('trail/<int:trail_pk>/add/', views.ReviewCreateView.as_view(), name='review-create'),
    path('<int:pk>/edit/', views.ReviewEditView.as_view(), name='review-edit'),
    path('<int:pk>/delete/', views.ReviewDeleteView.as_view(), name='review-delete'),
]
