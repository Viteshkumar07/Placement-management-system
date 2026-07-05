from django.contrib import admin
from .models import Skill, Job, Application, Offer

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'salary', 'minimum_gpa', 'is_active', 'deadline')
    list_filter = ('is_active', 'company', 'deadline')
    search_fields = ('title', 'company__company_name')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('student', 'job', 'status', 'eligibility_status', 'match_percentage')
    list_filter = ('status', 'eligibility_status', 'job__company')
    search_fields = ('student__user__username', 'job__title')

@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ('application', 'salary_package', 'status', 'joining_date')
    list_filter = ('status', 'joining_date')
    search_fields = ('application__student__user__username', 'application__job__title')
