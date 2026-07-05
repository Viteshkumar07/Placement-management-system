from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SkillViewSet, JobViewSet, ApplicationViewSet

router = DefaultRouter()
router.register(r'skills', SkillViewSet)
router.register(r'jobs', JobViewSet)
router.register(r'applications', ApplicationViewSet, basename='application')

urlpatterns = [
    path('', include(router.urls)),
]
