from django.contrib import admin
from .models import AIInteraction

@admin.register(AIInteraction)
class AIInteractionAdmin(admin.ModelAdmin):
    list_display = ['student', 'stage_number', 'tokens_used', 'timestamp']
    list_filter = ['stage_number']
