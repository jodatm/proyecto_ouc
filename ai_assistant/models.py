from django.db import models
from accounts.models import StudentProfile


class AIInteraction(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='ai_interactions')
    stage_number = models.IntegerField()
    prompt_sent = models.TextField()
    response_received = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    tokens_used = models.IntegerField(null=True, blank=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"IA Etapa {self.stage_number} — {self.student.user.username} ({self.timestamp:%Y-%m-%d %H:%M})"
