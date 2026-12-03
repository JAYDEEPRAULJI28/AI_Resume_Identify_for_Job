import re
from .text_extractor import extract_contact_info

# Skill Taxonomy Database
SKILL_TAXONOMY = [
    # Programming & Tech
    "python", "javascript", "typescript", "java", "c++", "c#", "golang", "ruby", "php", "rust", "swift",
    "django", "flask", "fastapi", "react", "next.js", "angular", "vue.js", "node.js", "express",
    "html", "css", "tailwind", "bootstrap", "sass", "rest api", "graphql", "websockets",
    "sql", "postgresql", "mysql", "mongodb", "sqlite", "redis", "elasticsearch", "firebase",
    "aws", "azure", "gcp", "docker", "kubernetes", "git", "github", "gitlab", "ci/cd", "terraform", "linux", "bash",
    # Data Science & AI
    "machine learning", "deep learning", "data science", "pandas", "numpy", "scikit-learn",
    "tensorflow", "pytorch", "nlp", "computer vision", "opencv", "power bi", "tableau", "spark", "airflow",
    # Soft & Management
    "agile", "scrum", "project management", "leadership", "communication", "problem solving",
    "teamwork", "system design", "microservices", "unit testing", "code review", "jira"
]

# High Impact Action Verbs
ACTION_VERBS = [
    "engineered", "developed", "spearheaded", "optimized", "architected", "implemented",
    "built", "scaled", "reduced", "increased", "transformed", "automated", "deployed",
    "designed", "managed", "led", "created", "integrated", "revamped", "refactored"
]

# Key Resume Sections
RESUME_SECTIONS = [
    "experience", "work history", "employment", "education", "skills", "projects",
    "certifications", "summary", "profile", "objective", "achievements"
]

def analyze_resume(text, target_job_title="Software Engineer", target_job_description=""):
    text_lower = text.lower()

    # 1. Contact Extraction & Score (15 points max)
    contact_info = extract_contact_info(text)
    contact_score = 0
    if contact_info['email']: contact_score += 6
    if contact_info['phone']: contact_score += 5
    if contact_info['links'] != "Not found": contact_score += 4

    # 2. Formatting & Structure Score (25 points max)
    formatting_score = 0
    sections_found = [sec for sec in RESUME_SECTIONS if sec in text_lower]
    if len(sections_found) >= 4:
        formatting_score += 15
    elif len(sections_found) >= 2:
        formatting_score += 10
    else:
        formatting_score += 5

    word_count = len(text.split())
    if 250 <= word_count <= 1200:
        formatting_score += 5
    else:
        formatting_score += 2

    bullet_points = text.count('\n-') + text.count('\n•') + text.count('\n*')
    if bullet_points >= 5:
        formatting_score += 5
    else:
        formatting_score += 2

    # 3. Detected Skills Extraction
    detected_skills = []
    for skill in SKILL_TAXONOMY:
        # Match whole words / skills
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            detected_skills.append(skill.capitalize())

    # 4. Target Job Description Skill Matching
    job_text = (target_job_title + " " + target_job_description).lower()
    required_skills = []
    for skill in SKILL_TAXONOMY:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, job_text):
            required_skills.append(skill.capitalize())

    if not required_skills:
        # Fallback default required skills if none provided in JD
        required_skills = ["Python", "Django", "JavaScript", "SQL", "Git", "REST API", "Docker", "HTML", "CSS"]

    matched_skills = [s for s in detected_skills if s.lower() in [r.lower() for r in required_skills]]
    missing_skills = [r for r in required_skills if r.lower() not in [d.lower() for d in detected_skills]]

    if required_skills:
        match_ratio = len(matched_skills) / len(required_skills)
        skill_match_score = min(35, int(match_ratio * 35))
    else:
        skill_match_score = 25

    # 5. Impact & Quantifiable Metrics Score (25 points max)
    impact_score = 0
    verbs_used = [verb for verb in ACTION_VERBS if re.search(r'\b' + verb + r'\b', text_lower)]
    if len(verbs_used) >= 5:
        impact_score += 15
    elif len(verbs_used) >= 2:
        impact_score += 10
    else:
        impact_score += 5

    # Check for quantifiable numbers / percentages
    metrics_matches = re.findall(r'\b\d+%\b|\$\d+|\b\d+\+\b|\b\d+\s*x\b', text_lower)
    if len(metrics_matches) >= 3:
        impact_score += 10
    elif len(metrics_matches) >= 1:
        impact_score += 5
    else:
        impact_score += 2

    # Overall Composite Score (0-100)
    overall_score = min(100, contact_score + formatting_score + skill_match_score + impact_score)

    # 6. Generate AI Improvement Recommendations
    suggestions = []

    if not contact_info['email']:
        suggestions.append("Critical: Add a clear email address at the top of your resume.")
    if not contact_info['phone']:
        suggestions.append("Missing Contact Info: Include your phone number for recruiter outreach.")
    if contact_info['links'] == "Not found":
        suggestions.append("Add Portfolio Links: Include clickable URLs for LinkedIn and GitHub/Portfolio.")

    if len(missing_skills) > 0:
        top_missing = ", ".join(missing_skills[:5])
        suggestions.append(f"Skill Gap Identified: Add missing high-demand skills: {top_missing}.")

    if len(verbs_used) < 4:
        suggestions.append("Use Action Verbs: Begin work experience bullet points with strong verbs (e.g., Engineered, Spearheaded, Optimized, Scaled).")

    if len(metrics_matches) < 2:
        suggestions.append("Add Quantifiable Results: Include specific metrics (e.g. 'Increased speed by 35%', 'Managed $10K budget').")

    if word_count < 250:
        suggestions.append("Expand Content: Your resume is too brief. Elaborate on your key projects and responsibilities.")

    if len(suggestions) < 3:
        suggestions.append("Formatting Tip: Ensure section headers (Work Experience, Education, Skills) are standard for optimal ATS parsing.")
        suggestions.append("Tailor Keyword Density: Align your project summaries closely with the key requirements of your target position.")

    return {
        'overall_score': overall_score,
        'contact_score': min(100, int((contact_score / 15) * 100)),
        'formatting_score': min(100, int((formatting_score / 25) * 100)),
        'skill_match_score': min(100, int((skill_match_score / 35) * 100)),
        'impact_score': min(100, int((impact_score / 25) * 100)),
        'contact_info': contact_info,
        'detected_skills': list(set(detected_skills)),
        'matched_skills': list(set(matched_skills)),
        'missing_skills': list(set(missing_skills)),
        'suggestions': suggestions,
        'word_count': word_count,
        'action_verbs_found': list(set(verbs_used))
    }
