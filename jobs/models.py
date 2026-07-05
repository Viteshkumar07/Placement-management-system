from django.db import models
from accounts.models import StudentProfile, CompanyProfile

class Skill(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Job(models.Model):
    company = models.ForeignKey(CompanyProfile, on_delete=models.CASCADE, related_name='jobs')
    title = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.TextField()
    salary = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=100, blank=True)
    required_skills = models.ManyToManyField(Skill, related_name='jobs')
    minimum_gpa = models.FloatField(default=0.0, help_text="Minimum GPA required to apply")
    minimum_attendance = models.FloatField(default=0.0, help_text="Minimum attendance percentage required")
    required_certifications = models.JSONField(default=list, blank=True, help_text="Specific certifications required")
    deadline = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} at {self.company.company_name}"

class Application(models.Model):
    STATUS_CHOICES = (
        ('applied', 'Applied'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
    )
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='applications')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    eligibility_status = models.BooleanField(default=False, help_text="Met academic eligibility criteria at time of application")
    match_percentage = models.FloatField(default=0.0)
    missing_skills = models.JSONField(default=list, blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'job')

    def __str__(self):
        return f"{self.student.user.username} - {self.job.title}"

class Offer(models.Model):
    OFFER_STATUS = (
        ('extended', 'Extended'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
    )
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='offer')
    salary_package = models.CharField(max_length=100)
    joining_date = models.DateField()
    status = models.CharField(max_length=20, choices=OFFER_STATUS, default='extended')
    offer_letter = models.FileField(upload_to='offers/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Offer for {self.application.student.user.username} - {self.application.job.title}"
