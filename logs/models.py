from django.db import models
from accounts.models import StudentProfile

EVENT_TYPES = [
    ('stage_started', 'Etapa iniciada'),
    ('stage_submitted', 'Etapa enviada'),
    ('stage_edited', 'Etapa editada'),
    ('ai_query_sent', 'Consulta IA enviada'),
    ('ai_response_received', 'Respuesta IA recibida'),
    ('dataset_viewed', 'Dataset visualizado'),
    ('dataset_filtered', 'Dataset filtrado'),
    ('survey_pre_completed', 'Encuesta pre completada'),
    ('survey_post_completed', 'Encuesta post completada'),
    ('session_completed', 'Sesión completada'),
]


class InteractionLog(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='logs')
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES)
    stage_number = models.IntegerField(null=True, blank=True)
    metadata = models.JSONField(default=dict)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.event_type} — {self.student.user.username} ({self.timestamp:%Y-%m-%d %H:%M})"


def log_event(student, event_type, stage=None, **metadata):
    InteractionLog.objects.create(
        student=student,
        event_type=event_type,
        stage_number=stage,
        metadata=metadata,
    )
