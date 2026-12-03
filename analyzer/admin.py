from django.contrib import admin
from .models import JobBenchmark, ResumeAnalysis

@admin.register(JobBenchmark)
class JobBenchmarkAdmin(admin.ModelAdmin):
    list_display = ('role_title', 'slug')
    prepopulated_fields = {'slug': ('role_title',)}
    search_fields = ('role_title', 'target_skills')

@admin.register(ResumeAnalysis)
class ResumeAnalysisAdmin(admin.ModelAdmin):
    list_display = ('filename', 'user', 'target_job_title', 'overall_score', 'created_at')
    list_filter = ('overall_score', 'created_at')
    search_fields = ('filename', 'target_job_title', 'extracted_email')
    readonly_fields = ('created_at',)
