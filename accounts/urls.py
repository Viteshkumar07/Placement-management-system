from django.urls import path
from .views import RegisterView, CustomTokenObtainPairView, StudentProfileView, CompanyProfileView, StudentSearchView
from .admin_views import AnalyticsDashboardView, ExportReportsView
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='api_register'),
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/student/', StudentProfileView.as_view(), name='student_profile'),
    path('profile/company/', CompanyProfileView.as_view(), name='company_profile'),
    path('students/search/', StudentSearchView.as_view(), name='student_search'),
    path('admin/analytics/', AnalyticsDashboardView.as_view(), name='admin_analytics'),
    path('admin/export/', ExportReportsView.as_view(), name='admin_export'),
]
