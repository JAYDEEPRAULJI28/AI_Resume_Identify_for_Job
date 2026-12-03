from django import forms
from django.contrib.auth.models import User
from .models import ResumeAnalysis, JobBenchmark

class ResumeUploadForm(forms.ModelForm):
    job_benchmark = forms.ModelChoiceField(
        queryset=JobBenchmark.objects.all(),
        required=False,
        empty_label="Select Target Job Role (Optional)",
        widget=forms.Select(attrs={'class': 'form-input'})
    )

    class Meta:
        model = ResumeAnalysis
        fields = ['file', 'target_job_title', 'target_job_description']
        widgets = {
            'file': forms.FileInput(attrs={'class': 'file-input-hidden', 'accept': '.pdf,.docx,.txt', 'id': 'resume_file_input'}),
            'target_job_title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Full Stack Developer, Data Scientist', 'required': 'required'}),
            'target_job_description': forms.Textarea(attrs={'class': 'form-input', 'rows': 4, 'placeholder': 'Paste target Job Description text here for ATS match analysis...'}),
        }

class JobMatchForm(forms.Form):
    target_job_title = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Senior Backend Engineer'}))
    target_job_description = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-input', 'rows': 6, 'placeholder': 'Paste job requirements and qualifications here...'}))

class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Create password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Confirm password'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Username'}),
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'Email Address'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data
