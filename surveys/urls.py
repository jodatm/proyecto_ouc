from django.urls import path
from . import views

urlpatterns = [
    path('pre/', views.pre_survey_view, name='pre_survey'),
    path('post/', views.post_survey_view, name='post_survey'),
]
