from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/activity/', permanent=False)),
    path('', include('accounts.urls')),
    path('survey/', include('surveys.urls')),
    path('activity/', include('experiment.urls')),
    path('ai/', include('ai_assistant.urls')),
    path('evaluation/', include('evaluation.urls')),
    path('dashboard/', include('dashboard.urls')),
]
