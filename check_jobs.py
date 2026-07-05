import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'placepilot.settings')
django.setup()
from jobs.models import Job
for j in Job.objects.all():
    print(f"ID: {j.id}, Title: {j.title}, Active: {j.is_active}, Company: {j.company.company_name}")
