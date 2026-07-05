from rest_framework import generics, permissions, filters
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import User, StudentProfile, CompanyProfile, ActivityLog
from jobs.models import Skill
from jobs.ai_utils import extract_text_from_pdf, extract_skills_with_spacy
from .serializers import RegisterSerializer, CustomTokenObtainPairSerializer, StudentProfileSerializer, CompanyProfileSerializer

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = RegisterSerializer

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

class StudentProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = StudentProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.student_profile

    def perform_update(self, serializer):
        profile = serializer.save()
        if 'resume_pdf' in self.request.FILES:
            ActivityLog.objects.create(user=self.request.user, action="Uploaded a new resume")
            
            # Parse resume and store skills
            all_skills = list(Skill.objects.all())
            text = extract_text_from_pdf(profile.resume_pdf)
            found_skills, _ = extract_skills_with_spacy(text, all_skills)
            
            profile.extracted_skills = found_skills
            profile.resume_score = min(len(found_skills) * 5.0, 100.0) # Simple scoring mechanism
            profile.save()

class CompanyProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = CompanyProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.company_profile

class StudentSearchView(generics.ListAPIView):
    serializer_class = StudentProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['user__username', 'extracted_skills']

    def get_queryset(self):
        return StudentProfile.objects.all().order_by('-resume_score')
