from django.contrib import admin
from .models import RubricEvaluation

@admin.register(RubricEvaluation)
class RubricEvaluationAdmin(admin.ModelAdmin):
    list_display = ['student', 'evaluator', 'total_score', 'evaluated_at']
