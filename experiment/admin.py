from django.contrib import admin
from .models import ActivitySession, StageSubmission

@admin.register(ActivitySession)
class ActivitySessionAdmin(admin.ModelAdmin):
    list_display = ['student', 'current_stage', 'is_complete', 'started_at']

@admin.register(StageSubmission)
class StageSubmissionAdmin(admin.ModelAdmin):
    list_display = ['session', 'stage_number', 'version', 'time_spent_seconds', 'submitted_at']
