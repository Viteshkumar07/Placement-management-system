from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Interview
from .serializers import InterviewSerializer
from jobs.views import IsCompany, IsStudent
from notifications.models import Notification

class InterviewViewSet(viewsets.ModelViewSet):
    serializer_class = InterviewSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'student':
            return Interview.objects.filter(application__student=user.student_profile)
        elif user.role == 'company':
            return Interview.objects.filter(application__job__company=user.company_profile)
        return Interview.objects.all()

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsCompany()]
        return [permissions.IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Conflict checking logic
        application_id = request.data.get('application')
        scheduled_time = serializer.validated_data.get('scheduled_time')
        end_time = serializer.validated_data.get('end_time')
        
        if not end_time:
            from datetime import timedelta
            end_time = scheduled_time + timedelta(hours=1)
            
        from jobs.models import Application
        from django.db.models import Q
        application = Application.objects.get(id=application_id)
        student = application.student
        
        conflicts = Interview.objects.filter(
            application__student=student,
            status='scheduled'
        ).filter(
            Q(scheduled_time__lt=end_time, end_time__gt=scheduled_time)
        )
        
        if conflicts.exists():
            return Response({'error': 'Scheduling conflict detected for this candidate.'}, status=status.HTTP_400_BAD_REQUEST)
            
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        scheduled_time = serializer.validated_data.get('scheduled_time')
        end_time = serializer.validated_data.get('end_time')
        if not end_time:
            from datetime import timedelta
            end_time = scheduled_time + timedelta(hours=1)
            
        interview = serializer.save(end_time=end_time)
        Notification.objects.create(
            recipient=interview.application.student.user,
            message=f"A {interview.get_round_type_display()} for {interview.application.job.title} has been scheduled."
        )

    @action(detail=True, methods=['post'], permission_classes=[IsCompany])
    def change_status(self, request, pk=None):
        interview = self.get_object()
        new_status = request.data.get('status')
        if new_status in dict(Interview.STATUS_CHOICES).keys():
            interview.status = new_status
            interview.save()
            Notification.objects.create(
                recipient=interview.application.student.user,
                message=f"Your interview for {interview.application.job.title} is now {new_status}."
            )
            return Response({'status': f'Interview marked as {new_status}'})
        return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
