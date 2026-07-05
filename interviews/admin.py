from django.contrib import admin
from .models import Interview

@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ('get_student', 'get_job', 'round_type', 'status', 'scheduled_time', 'feedback_score')
    list_filter = ('status', 'round_type')
    search_fields = ('application__student__user__username', 'application__job__title')

    def get_student(self, obj):
        return obj.application.student.user.username
    get_student.short_description = 'Student'

    def get_job(self, obj):
        return obj.application.job.title
    get_job.short_description = 'Job'
