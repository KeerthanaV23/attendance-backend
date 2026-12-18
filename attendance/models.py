from django.conf import settings
from django.db import models

class Attendance(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField()
    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)
    class Meta:
        unique_together = ("user", "date")

class Task(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField()
    text = models.TextField(blank=True)
    file = models.FileField(upload_to="tasks/", blank=True)
    created = models.DateTimeField(auto_now_add=True)
