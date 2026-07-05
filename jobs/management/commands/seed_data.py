from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from accounts.models import User, StudentProfile, CompanyProfile
from jobs.models import Skill, Job, Application

class Command(BaseCommand):
    help = 'Seeds the database with sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding data...")

        # Create Admin
        admin, created = User.objects.get_or_create(username='admin', email='admin@placepilot.com', role='admin')
        if created:
            admin.set_password('password123')
            admin.is_staff = True
            admin.is_superuser = True
            admin.save()
            self.stdout.write(self.style.SUCCESS('Admin created'))

        # Create Skills
        skills = ['Python', 'Django', 'Machine Learning', 'React', 'JavaScript', 'SQL', 'NLP']
        skill_objs = []
        for s in skills:
            obj, _ = Skill.objects.get_or_create(name=s)
            skill_objs.append(obj)
        self.stdout.write(self.style.SUCCESS('Skills created'))

        # Create Company
        company_user, created = User.objects.get_or_create(username='techcorp', email='hr@techcorp.com', role='company')
        if created:
            company_user.set_password('password123')
            company_user.save()
            CompanyProfile.objects.create(
                user=company_user,
                company_name='TechCorp Innovations',
                industry='Software',
                description='Leading tech company in AI and Web solutions.'
            )
        company_profile = company_user.company_profile
        self.stdout.write(self.style.SUCCESS('Company created'))

        # Create Student
        student_user, created = User.objects.get_or_create(username='john_doe', email='john@student.com', role='student')
        if created:
            student_user.set_password('password123')
            student_user.save()
            StudentProfile.objects.create(
                user=student_user,
                graduation_year=2026,
                department='Computer Science',
                gpa=3.8,
                attendance_percentage=92.5,
                certifications=['AWS Cloud Practitioner', 'Google Data Analytics'],
                course_completion_status=True,
                github_link='https://github.com/johndoe'
            )
        student_profile = student_user.student_profile
        self.stdout.write(self.style.SUCCESS('Student created'))

        # Create Jobs
        job1, created = Job.objects.get_or_create(
            company=company_profile,
            title='Backend Django Developer',
            description='Looking for a strong Python/Django developer to build scalable APIs.',
            requirements='Experience with Python, Django, DRF, and SQL databases.',
            salary='$80,000 - $120,000',
            minimum_gpa=3.0,
            minimum_attendance=75.0,
            deadline=timezone.now().date() + timedelta(days=30)
        )
        if created:
            job1.required_skills.add(Skill.objects.get(name='Python'), Skill.objects.get(name='Django'), Skill.objects.get(name='SQL'))

        job2, created = Job.objects.get_or_create(
            company=company_profile,
            title='Machine Learning Engineer',
            description='Develop and deploy state-of-the-art NLP models.',
            requirements='Must know Machine Learning, Python, and NLP.',
            salary='$100,000 - $140,000',
            minimum_gpa=3.5,
            minimum_attendance=80.0,
            required_certifications=['AWS Cloud Practitioner'],
            deadline=timezone.now().date() + timedelta(days=45)
        )
        if created:
            job2.required_skills.add(Skill.objects.get(name='Python'), Skill.objects.get(name='Machine Learning'), Skill.objects.get(name='NLP'))

        self.stdout.write(self.style.SUCCESS('Jobs created'))

        # Create Application
        app, created = Application.objects.get_or_create(
            student=student_profile,
            job=job1,
            defaults={
                'status': 'shortlisted',
                'match_percentage': 85.5,
                'eligibility_status': True,
                'missing_skills': ['SQL']
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Sample application created'))

        self.stdout.write(self.style.SUCCESS('Database successfully seeded!'))
