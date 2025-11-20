from django.db import models
from django.contrib.auth.models import User
from .models import Constituency

class ReporterProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='reporter_profile')
    constituency = models.ForeignKey(Constituency, on_delete=models.CASCADE)
    mobile_number = models.CharField(max_length=15, blank=True)
    is_active_reporter = models.BooleanField(default=True)
    last_activity = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'constituency']
    
    def __str__(self):
        return f"{self.user.username} - {self.constituency.name}"

class ReporterPasswordReset(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    old_password = models.CharField(max_length=100)
    new_password = models.CharField(max_length=100)
    reset_timestamp = models.DateTimeField(auto_now_add=True)
    is_successful = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.username} password reset at {self.reset_timestamp}"