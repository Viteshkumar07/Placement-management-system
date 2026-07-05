from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator

class User(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('company', 'Company'),
        ('admin', 'Admin'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    is_email_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.username

class StudentProfile(models.fields.related.OneToOneField):
    pass # Wait, let's just do it cleanly

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    resume_pdf = models.FileField(upload_to='resumes/', null=True, blank=True, validators=[FileExtensionValidator(allowed_extensions=['pdf'])])
    github_link = models.URLField(max_length=200, blank=True)
    linkedin_link = models.URLField(max_length=200, blank=True)
    graduation_year = models.IntegerField(null=True, blank=True)
    department = models.CharField(max_length=100, blank=True)
    gpa = models.FloatField(default=0.0, help_text="Current GPA (e.g. out of 4.0 or 10.0)")
    attendance_percentage = models.FloatField(default=0.0, help_text="Overall attendance percentage")
    certifications = models.JSONField(default=list, blank=True, help_text="List of verified certifications")
    course_completion_status = models.BooleanField(default=False)
    extracted_skills = models.JSONField(default=list, blank=True)
    resume_score = models.FloatField(default=0.0)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"

class CompanyProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='company_profile')
    company_name = models.CharField(max_length=150)
    website = models.URLField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    industry = models.CharField(max_length=100, blank=True)
    
    def __str__(self):
        return self.company_name

class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    action = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.action}"
