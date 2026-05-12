from django.urls import path
from . import views

urlpatterns = [
    path('', views.evaluation_list, name='evaluation_list'),
    path('<int:student_id>/', views.evaluate_student, name='evaluate_student'),
]
