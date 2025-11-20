from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class District(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    
    def __str__(self):
        return self.name

class Constituency(models.Model):
    name = models.CharField(max_length=100)
    district = models.ForeignKey(District, on_delete=models.CASCADE)
    constituency_type = models.CharField(max_length=20, choices=[
        ('Assembly', 'Assembly Constituency'),
        ('Parliamentary', 'Parliamentary Constituency')
    ])
    
    def __str__(self):
        return f"{self.name} ({self.district.name})"

class Party(models.Model):
    name = models.CharField(max_length=100)
    short_name = models.CharField(max_length=10)
    symbol = models.CharField(max_length=50)
    
    def __str__(self):
        return self.short_name

class Candidate(models.Model):
    name = models.CharField(max_length=100)
    party = models.ForeignKey(Party, on_delete=models.CASCADE)
    constituency = models.ForeignKey(Constituency, on_delete=models.CASCADE)
    age = models.IntegerField()
    
    def __str__(self):
        return f"{self.name} ({self.party.short_name})"

class VoteEntry(models.Model):
    constituency = models.ForeignKey(Constituency, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    vote_count = models.IntegerField()
    vote_percentage = models.FloatField(null=True, blank=True)
    total_votes_in_constituency = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    entered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        unique_together = ['constituency', 'candidate']
    
    def save(self, *args, **kwargs):
        if self.total_votes_in_constituency > 0:
            self.vote_percentage = (self.vote_count / self.total_votes_in_constituency) * 100
        super().save(*args, **kwargs)
    
class VoteRound(models.Model):
    constituency = models.ForeignKey(Constituency, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    round_number = models.IntegerField()  # 1 to 250
    votes_in_round = models.IntegerField(default=0)
    cumulative_votes = models.IntegerField(default=0)  # Running total
    timestamp = models.DateTimeField(auto_now_add=True)
    entered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        unique_together = ['constituency', 'candidate', 'round_number']
        ordering = ['round_number']
    
    def __str__(self):
        return f"Round {self.round_number}: {self.candidate.name} - {self.votes_in_round} votes"

class CountingBatch(models.Model):
    constituency = models.ForeignKey(Constituency, on_delete=models.CASCADE)
    batch_number = models.IntegerField()  # 1 to 18 (250/14 ≈ 18 batches)
    start_round = models.IntegerField()
    end_round = models.IntegerField()
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    entered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        unique_together = ['constituency', 'batch_number']
        ordering = ['batch_number']
    
    def __str__(self):
        return f"Batch {self.batch_number}: Rounds {self.start_round}-{self.end_round} ({self.constituency.name})"

class LiveResults(models.Model):
    constituency = models.ForeignKey(Constituency, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    current_votes = models.IntegerField(default=0)
    current_percentage = models.FloatField(default=0.0)
    rounds_counted = models.IntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['constituency', 'candidate']
    
    def __str__(self):
        return f"{self.candidate.name}: {self.current_votes} votes ({self.current_percentage}%)"

class Booth(models.Model):
    constituency = models.ForeignKey(Constituency, on_delete=models.CASCADE)
    booth_number = models.CharField(max_length=20)
    booth_name = models.CharField(max_length=200)
    location = models.CharField(max_length=200, blank=True)
    total_voters = models.IntegerField(default=0)
    votes_polled = models.IntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['constituency', 'booth_number']
        ordering = ['booth_number']
    
    def __str__(self):
        return f"Booth {self.booth_number}: {self.booth_name} ({self.constituency.name})"

class BoothResult(models.Model):
    booth = models.ForeignKey(Booth, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    votes = models.IntegerField(default=0)
    timestamp = models.DateTimeField(auto_now_add=True)
    entered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        unique_together = ['booth', 'candidate']
    
    def __str__(self):
        return f"{self.candidate.name}: {self.votes} votes (Booth {self.booth.booth_number})"

class ReporterActivity(models.Model):
    ACTIVITY_TYPES = [
        ('booth_entry', 'Booth Entry'),
        ('round_entry', 'Round Entry'),
        ('update', 'Update'),
        ('completion', 'Completion'),
    ]
    
    reporter = models.ForeignKey(User, on_delete=models.CASCADE)
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    constituency = models.ForeignKey(Constituency, on_delete=models.CASCADE, null=True, blank=True)
    booth = models.ForeignKey(Booth, on_delete=models.CASCADE, null=True, blank=True)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.reporter.username}: {self.activity_type} at {self.timestamp}"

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
