from django.contrib import admin
from .models import User, StudentProfile, CompanyProfile, ActivityLog

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role', 'is_email_verified', 'is_active')
    list_filter = ('role', 'is_email_verified', 'is_active')
    search_fields = ('username', 'email')

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'graduation_year', 'gpa', 'attendance_percentage')
    list_filter = ('department', 'graduation_year', 'course_completion_status')
    search_fields = ('user__username', 'user__email', 'department')

@admin.register(CompanyProfile)
class CompanyProfileAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'user', 'industry')
    list_filter = ('industry',)
    search_fields = ('company_name', 'user__username', 'industry')

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'timestamp')
    list_filter = ('timestamp',)
    search_fields = ('user__username', 'action')
