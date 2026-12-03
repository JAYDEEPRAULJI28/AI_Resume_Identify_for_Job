from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify

class JobBenchmark(models.Model):
    role_title = models.CharField(max_length=150)
    slug = models.SlugField(unique=True, blank=True)
    target_skills = models.TextField(help_text="Comma-separated skills list")
    description = models.TextField()

    class Meta:
        ordering = ['role_title']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.role_title)
        super().save(*args, **kwargs)

    def get_skills_list(self):
        return [s.strip().lower() for s in self.target_skills.split(',') if s.strip()]

    def __str__(self):
        return self.role_title

class ResumeAnalysis(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='analyses')
    filename = models.CharField(max_length=255)
    file = models.FileField(upload_to='resumes/', null=True, blank=True)
    target_job_title = models.CharField(max_length=200, default='Software Engineer')
    target_job_description = models.TextField(blank=True)
    
    # ATS Scores (0 - 100)
    overall_score = models.IntegerField(default=0)
    contact_score = models.IntegerField(default=0)
    formatting_score = models.IntegerField(default=0)
    skill_match_score = models.IntegerField(default=0)
    impact_score = models.IntegerField(default=0)
    
    # Extracted metadata
    extracted_email = models.CharField(max_length=150, blank=True)
    extracted_phone = models.CharField(max_length=50, blank=True)
    extracted_links = models.TextField(blank=True)
    
    # Structured Analysis Lists (JSON)
    detected_skills = models.JSONField(default=list)
    matched_skills = models.JSONField(default=list)
    missing_skills = models.JSONField(default=list)
    suggestions = models.JSONField(default=list)
    
    raw_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def score_badge_color(self):
        if self.overall_score >= 80:
            return "#10b981" # Emerald Green
        elif self.overall_score >= 60:
            return "#f59e0b" # Amber Warning
        return "#ef4444" # Red Alert

    def __str__(self):
        return f"{self.filename} - Score: {self.overall_score}% ({self.created_at.strftime('%Y-%m-%d')})"
