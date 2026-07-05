from django.db import models
from jobs.models import Application

class Interview(models.Model):
    STATUS_CHOICES = (
        ('scheduled', 'Scheduled'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    ROUND_CHOICES = (
        ('aptitude', 'Aptitude Test'),
        ('technical', 'Technical Round'),
        ('hr', 'HR Round'),
        ('group_discussion', 'Group Discussion'),
    )
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='interviews')
    round_type = models.CharField(max_length=30, choices=ROUND_CHOICES, default='technical')
    scheduled_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True, help_text="Used for conflict checking")
    meeting_link = models.URLField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    notes = models.TextField(blank=True)
    feedback_score = models.FloatField(null=True, blank=True, help_text="Company feedback score (e.g., out of 5 or 10)")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_round_type_display()} for {self.application.student.user.username} - {self.application.job.title}"
