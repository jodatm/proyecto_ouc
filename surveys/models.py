from django.db import models
from accounts.models import StudentProfile


class PreSurvey(models.Model):
    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE)
    data_experience = models.IntegerField()
    ai_experience = models.IntegerField()
    confidence_before = models.IntegerField()
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pre-encuesta de {self.student.user.username}"


class PostSurvey(models.Model):
    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE)
    confidence_after = models.IntegerField()
    difficulty_stage_1 = models.IntegerField()
    difficulty_stage_2 = models.IntegerField()
    difficulty_stage_3 = models.IntegerField()
    difficulty_stage_4 = models.IntegerField()
    difficulty_stage_5 = models.IntegerField()
    ai_usefulness_stage_2 = models.IntegerField(null=True, blank=True)
    ai_usefulness_stage_3 = models.IntegerField(null=True, blank=True)
    ai_usefulness_stage_4 = models.IntegerField(null=True, blank=True)
    ai_limited_thinking = models.IntegerField(null=True, blank=True)
    open_difficult = models.TextField(blank=True)
    open_would_change = models.TextField(blank=True)
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Post-encuesta de {self.student.user.username}"
