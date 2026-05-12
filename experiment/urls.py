from django.urls import path
from . import views

urlpatterns = [
    path('', views.activity_home, name='activity_home'),
    path('stage/<int:stage_num>/', views.stage_view, name='stage'),
    path('complete/', views.activity_complete, name='activity_complete'),
    path('thank-you/', views.thank_you, name='thank_you'),
    path('dataset/', views.dataset_view, name='dataset'),
]
