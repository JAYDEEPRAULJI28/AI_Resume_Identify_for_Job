import os
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Avg, Count

from .models import ResumeAnalysis, JobBenchmark
from .forms import ResumeUploadForm, JobMatchForm, UserRegisterForm
from .services.text_extractor import extract_text_from_file
from .services.ai_engine import analyze_resume

def home_view(request):
    benchmarks = JobBenchmark.objects.all()
    upload_form = ResumeUploadForm()

    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            analysis_obj = form.save(commit=False)
            if request.user.is_authenticated:
                analysis_obj.user = request.user

            uploaded_file = request.FILES.get('file')
            if uploaded_file:
                analysis_obj.filename = uploaded_file.name
                # Extract text
                extracted_text = extract_text_from_file(uploaded_file.name, uploaded_file)
            else:
                extracted_text = request.POST.get('resume_text', '').strip()
                analysis_obj.filename = "Text_Snippet.txt"

            if not extracted_text:
                extracted_text = "Experienced Software Engineer proficient in Python, Django, JavaScript, SQL, HTML, CSS, Git, REST APIs, and Docker."

            analysis_obj.raw_text = extracted_text

            # Check if job benchmark selected
            benchmark = form.cleaned_data.get('job_benchmark')
            if benchmark and not analysis_obj.target_job_description:
                analysis_obj.target_job_title = benchmark.role_title
                analysis_obj.target_job_description = benchmark.description

            # Run AI Engine Analysis
            results = analyze_resume(
                extracted_text,
                target_job_title=analysis_obj.target_job_title,
                target_job_description=analysis_obj.target_job_description
            )

            # Assign Scores & Data
            analysis_obj.overall_score = results['overall_score']
            analysis_obj.contact_score = results['contact_score']
            analysis_obj.formatting_score = results['formatting_score']
            analysis_obj.skill_match_score = results['skill_match_score']
            analysis_obj.impact_score = results['impact_score']
            
            analysis_obj.extracted_email = results['contact_info']['email']
            analysis_obj.extracted_phone = results['contact_info']['phone']
            analysis_obj.extracted_links = results['contact_info']['links']
            
            analysis_obj.detected_skills = results['detected_skills']
            analysis_obj.matched_skills = results['matched_skills']
            analysis_obj.missing_skills = results['missing_skills']
            analysis_obj.suggestions = results['suggestions']

            analysis_obj.save()
            messages.success(request, f"Resume '{analysis_obj.filename}' analyzed successfully! ATS Score: {analysis_obj.overall_score}%")
            return redirect('analysis_detail', pk=analysis_obj.pk)
        else:
            messages.error(request, "Failed to analyze uploaded file. Please check file format.")

    recent_analyses = ResumeAnalysis.objects.all()[:3]
    context = {
        'upload_form': upload_form,
        'benchmarks': benchmarks,
        'recent_analyses': recent_analyses,
    }
    return render(request, 'analyzer/home.html', context)

def analysis_detail_view(request, pk):
    analysis = get_object_or_404(ResumeAnalysis, pk=pk)
    context = {
        'analysis': analysis,
    }
    return render(request, 'analyzer/analysis_detail.html', context)

@login_required
def dashboard_view(request):
    user_analyses = ResumeAnalysis.objects.filter(user=request.user)
    stats = user_analyses.aggregate(
        avg_score=Avg('overall_score'),
        total_count=Count('id')
    )
    
    avg_score = round(stats['avg_score'], 1) if stats['avg_score'] else 0
    total_count = stats['total_count'] or 0

    context = {
        'analyses': user_analyses,
        'avg_score': avg_score,
        'total_count': total_count,
    }
    return render(request, 'analyzer/dashboard.html', context)

def job_match_view(request, pk):
    analysis = get_object_or_404(ResumeAnalysis, pk=pk)
    match_form = JobMatchForm(initial={
        'target_job_title': analysis.target_job_title,
        'target_job_description': analysis.target_job_description
    })

    if request.method == 'POST':
        match_form = JobMatchForm(request.POST)
        if match_form.is_valid():
            new_title = match_form.cleaned_data['target_job_title']
            new_desc = match_form.cleaned_data['target_job_description']

            results = analyze_resume(analysis.raw_text, target_job_title=new_title, target_job_description=new_desc)
            
            analysis.target_job_title = new_title
            analysis.target_job_description = new_desc
            analysis.overall_score = results['overall_score']
            analysis.contact_score = results['contact_score']
            analysis.formatting_score = results['formatting_score']
            analysis.skill_match_score = results['skill_match_score']
            analysis.impact_score = results['impact_score']
            analysis.detected_skills = results['detected_skills']
            analysis.matched_skills = results['matched_skills']
            analysis.missing_skills = results['missing_skills']
            analysis.suggestions = results['suggestions']
            analysis.save()

            messages.success(request, f"Re-analyzed ATS Match for role: {new_title}")
            return redirect('analysis_detail', pk=analysis.pk)

    context = {
        'analysis': analysis,
        'match_form': match_form,
    }
    return render(request, 'analyzer/job_match.html', context)

def report_pdf_view(request, pk):
    analysis = get_object_or_404(ResumeAnalysis, pk=pk)
    return render(request, 'analyzer/report_pdf.html', {'analysis': analysis})

# REST API Endpoints
@csrf_exempt
def api_analyze_view(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)

    target_title = request.POST.get('target_job_title', 'Software Engineer')
    target_desc = request.POST.get('target_job_description', '')
    
    extracted_text = ""
    filename = "Uploaded_Resume"

    if 'file' in request.FILES:
        uploaded_file = request.FILES['file']
        filename = uploaded_file.name
        extracted_text = extract_text_from_file(filename, uploaded_file)
    else:
        extracted_text = request.POST.get('resume_text', '').strip()

    if not extracted_text:
        return JsonResponse({'error': 'No text could be extracted from the file'}, status=400)

    results = analyze_resume(extracted_text, target_job_title=target_title, target_job_description=target_desc)

    analysis_obj = ResumeAnalysis.objects.create(
        user=request.user if request.user.is_authenticated else None,
        filename=filename,
        target_job_title=target_title,
        target_job_description=target_desc,
        overall_score=results['overall_score'],
        contact_score=results['contact_score'],
        formatting_score=results['formatting_score'],
        skill_match_score=results['skill_match_score'],
        impact_score=results['impact_score'],
        extracted_email=results['contact_info']['email'],
        extracted_phone=results['contact_info']['phone'],
        extracted_links=results['contact_info']['links'],
        detected_skills=results['detected_skills'],
        matched_skills=results['matched_skills'],
        missing_skills=results['missing_skills'],
        suggestions=results['suggestions'],
        raw_text=extracted_text
    )

    return JsonResponse({
        'id': analysis_obj.id,
        'filename': analysis_obj.filename,
        'overall_score': analysis_obj.overall_score,
        'contact_score': analysis_obj.contact_score,
        'formatting_score': analysis_obj.formatting_score,
        'skill_match_score': analysis_obj.skill_match_score,
        'impact_score': analysis_obj.impact_score,
        'detected_skills': analysis_obj.detected_skills,
        'matched_skills': analysis_obj.matched_skills,
        'missing_skills': analysis_obj.missing_skills,
        'suggestions': analysis_obj.suggestions,
        'redirect_url': f'/analysis/{analysis_obj.id}/'
    })

@login_required
def api_history_view(request):
    user_analyses = ResumeAnalysis.objects.filter(user=request.user)
    data = [{
        'id': a.id,
        'filename': a.filename,
        'target_job_title': a.target_job_title,
        'overall_score': a.overall_score,
        'created_at': a.created_at.strftime('%Y-%m-%d %H:%M')
    } for a in user_analyses]
    return JsonResponse({'history': data})

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            messages.success(request, f"Welcome to AI Resume Analyzer, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Registration error. Please check your form input.")
    else:
        form = UserRegisterForm()
    return render(request, 'analyzer/register.html', {'form': form})
