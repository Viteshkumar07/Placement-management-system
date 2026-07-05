from rest_framework import viewsets, permissions, status, filters
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from .models import Skill, Job, Application
from .serializers import SkillSerializer, JobSerializer, ApplicationSerializer
from accounts.models import ActivityLog
from notifications.models import Notification
from .ai_utils import process_application

class IsCompany(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'company')

class IsStudent(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'student')

class SkillViewSet(viewsets.ModelViewSet):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    permission_classes = [permissions.IsAuthenticated]

class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.filter(is_active=True).order_by('-created_at')
    serializer_class = JobSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['company__company_name', 'location']
    search_fields = ['title', 'required_skills__name', 'salary']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsCompany()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        company_name = self.request.data.get('company_name')
        profile = self.request.user.company_profile
        if company_name and (not profile.company_name or profile.company_name != company_name):
            profile.company_name = company_name
            profile.save()
            
        serializer.save(company=profile)

class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'student':
            return Application.objects.filter(student=user.student_profile)
        elif user.role == 'company':
            return Application.objects.filter(job__company=user.company_profile)
        return Application.objects.all()

    def get_permissions(self):
        if self.action == 'create':
            return [IsStudent()]
        elif self.action in ['update', 'partial_update']:
            # Only companies can update status (shortlist/reject)
            return [IsCompany()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        student = self.request.user.student_profile
        
        # Save initially to create the Application instance
        application = serializer.save(student=student)
        
        # Call AI Processing and Eligibility Check
        application = process_application(application)
        
        job = application.job

        ActivityLog.objects.create(user=self.request.user, action=f"Applied for job: {job.title}")
        Notification.objects.create(
            recipient=job.company.user,
            message=f"{self.request.user.username} applied for {job.title} ({application.match_percentage}% match, {'Eligible' if application.eligibility_status else 'Not Eligible'})"
        )

    @action(detail=True, methods=['post'], permission_classes=[IsCompany])
    def change_status(self, request, pk=None):
        application = self.get_object()
        new_status = request.data.get('status')
        if new_status in ['shortlisted', 'rejected']:
            application.status = new_status
            application.save()
            
            ActivityLog.objects.create(user=self.request.user, action=f"Marked {application.student.user.username} as {new_status}")
            Notification.objects.create(
                recipient=application.student.user,
                message=f"Your application for {application.job.title} at {application.job.company.company_name} was {new_status}."
            )
            
            return Response({'status': f'Application marked as {new_status}'})
        return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
