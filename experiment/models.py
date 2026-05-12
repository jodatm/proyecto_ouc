from django.db import models
from accounts.models import StudentProfile


class ActivitySession(models.Model):
    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE)
    current_stage = models.IntegerField(default=1)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    is_complete = models.BooleanField(default=False)

    def __str__(self):
        return f"Sesión de {self.student.user.username} — Etapa {self.current_stage}"


class StageSubmission(models.Model):
    session = models.ForeignKey(ActivitySession, on_delete=models.CASCADE, related_name='submissions')
    stage_number = models.IntegerField()
    content = models.TextField()
    time_spent_seconds = models.IntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)
    version = models.IntegerField(default=1)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"Etapa {self.stage_number} v{self.version} — {self.session.student.user.username}"
