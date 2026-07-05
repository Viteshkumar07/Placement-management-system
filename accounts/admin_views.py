from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.db.models import Count
from django.http import HttpResponse
import csv

from accounts.models import User, StudentProfile, CompanyProfile, ActivityLog
from jobs.models import Job, Application
from interviews.models import Interview

class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'admin')

class AnalyticsDashboardView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        total_students = StudentProfile.objects.count()
        total_companies = CompanyProfile.objects.count()
        total_jobs = Job.objects.count()
        total_applications = Application.objects.count()
        total_interviews = Interview.objects.count()
        
        # Additional stats
        applications_by_status = list(Application.objects.values('status').annotate(count=Count('id')))

        activities = ActivityLog.objects.order_by('-timestamp')[:10]
        recent_activities = [
            {'user': act.user.username, 'action': act.action, 'timestamp': act.timestamp}
            for act in activities
        ]

        data = {
            'total_students': total_students,
            'total_companies': total_companies,
            'total_jobs': total_jobs,
            'total_applications': total_applications,
            'total_interviews': total_interviews,
            'applications_by_status': applications_by_status,
            'recent_activities': recent_activities
        }
        return Response(data)

class ExportReportsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        report_type = request.query_params.get('type', 'applications')
        
        response = HttpResponse(content_type='text/csv')
        
        if report_type == 'applications':
            response['Content-Disposition'] = 'attachment; filename="applications_report.csv"'
            writer = csv.writer(response)
            writer.writerow(['Student Username', 'Job Title', 'Company', 'Status', 'Match Percentage', 'Applied At'])
            
            for app in Application.objects.select_related('student__user', 'job__company').all():
                writer.writerow([
                    app.student.user.username,
                    app.job.title,
                    app.job.company.company_name,
                    app.status,
                    app.match_percentage,
                    app.applied_at.strftime("%Y-%m-%d %H:%M")
                ])
        
        elif report_type == 'jobs':
            response['Content-Disposition'] = 'attachment; filename="jobs_report.csv"'
            writer = csv.writer(response)
            writer.writerow(['Company', 'Title', 'Salary', 'Deadline', 'Status'])
            
            for job in Job.objects.select_related('company').all():
                writer.writerow([
                    job.company.company_name,
                    job.title,
                    job.salary,
                    job.deadline.strftime("%Y-%m-%d"),
                    'Active' if job.is_active else 'Inactive'
                ])
                
        else:
            return Response({'error': 'Invalid report type'}, status=400)
            
        return response
