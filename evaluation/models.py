from django.db import models
from django.contrib.auth.models import User
from accounts.models import StudentProfile


class RubricEvaluation(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='evaluations')
    evaluator = models.ForeignKey(User, on_delete=models.CASCADE)
    clarity = models.IntegerField()
    insight_quality = models.IntegerField()
    narrative_coherence = models.IntegerField()
    transparency = models.IntegerField()
    alternative_hypotheses = models.IntegerField()
    total_score = models.IntegerField(editable=False, default=0)
    comments = models.TextField(blank=True)
    evaluated_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.total_score = (
            self.clarity + self.insight_quality +
            self.narrative_coherence + self.transparency +
            self.alternative_hypotheses
        )
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Evaluación de {self.student.user.username} — {self.total_score}/20"
