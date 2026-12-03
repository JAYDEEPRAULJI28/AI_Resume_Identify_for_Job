from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('analysis/<int:pk>/', views.analysis_detail_view, name='analysis_detail'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('job-match/<int:pk>/', views.job_match_view, name='job_match'),
    path('download-report/<int:pk>/', views.report_pdf_view, name='report_pdf'),
    
    # REST API
    path('api/analyze/', views.api_analyze_view, name='api_analyze'),
    path('api/history/', views.api_history_view, name='api_history'),
    
    # Auth
    path('accounts/register/', views.signup_view, name='register'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='analyzer/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
]
