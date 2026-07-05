from rest_framework import serializers
from .models import Skill, Job, Application
from accounts.serializers import CompanyProfileSerializer, StudentProfileSerializer

class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = '__all__'

class JobSerializer(serializers.ModelSerializer):
    company = CompanyProfileSerializer(read_only=True)
    required_skills = SkillSerializer(many=True, read_only=True)
    required_skills_ids = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(),
        many=True,
        write_only=True,
        source='required_skills'
    )

    class Meta:
        model = Job
        fields = '__all__'
        read_only_fields = ('company',)

    def create(self, validated_data):
        skills = validated_data.pop('required_skills', [])
        job = Job.objects.create(**validated_data)
        job.required_skills.set(skills)
        return job

class ApplicationSerializer(serializers.ModelSerializer):
    student = StudentProfileSerializer(read_only=True)
    job = JobSerializer(read_only=True)
    job_id = serializers.PrimaryKeyRelatedField(
        queryset=Job.objects.all(),
        write_only=True,
        source='job'
    )

    class Meta:
        model = Application
        fields = '__all__'
        read_only_fields = ('student', 'status', 'match_percentage', 'missing_skills')

    def create(self, validated_data):
        # We will override this in the view to run the AI matching
        return super().create(validated_data)
