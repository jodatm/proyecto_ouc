from django.contrib import admin
from .models import InteractionLog

@admin.register(InteractionLog)
class InteractionLogAdmin(admin.ModelAdmin):
    list_display = ['student', 'event_type', 'stage_number', 'timestamp']
    list_filter = ['event_type', 'stage_number']
