import random
from django.db import models
from django.contrib.auth.models import User


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    group = models.CharField(max_length=1, choices=[('A', 'IA Guiada'), ('B', 'Control')])
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=20, null=True, blank=True)
    course = models.CharField(max_length=100, null=True, blank=True)
    registered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} — Grupo {self.group}"


def assign_group():
    count_a = StudentProfile.objects.filter(group='A').count()
    count_b = StudentProfile.objects.filter(group='B').count()
    if count_a < count_b:
        return 'A'
    elif count_b < count_a:
        return 'B'
    return random.choice(['A', 'B'])
