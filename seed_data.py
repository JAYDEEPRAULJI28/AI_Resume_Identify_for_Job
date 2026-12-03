import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'resume_config.settings')
django.setup()

from django.contrib.auth.models import User
from analyzer.models import JobBenchmark, ResumeAnalysis

def seed():
    print("[*] Seeding AI Resume Analyzer database...")

    # 1. Create Admin Superuser
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@resumeai.com', 'admin123')
        print("  [+] Created superuser: admin / admin123")

    # 2. Create demo user
    demo_user, created = User.objects.get_or_create(
        username='demo',
        defaults={
            'email': 'demo@resumeai.com',
            'first_name': 'Demo',
            'last_name': 'User',
        }
    )
    if created:
        demo_user.set_password('demo1234')
        demo_user.save()
        print("  [+] Created demo user: demo / demo1234")

    # 3. Seed Job Benchmarks
    benchmarks = [
        {
            'role_title': 'Full Stack Developer',
            'target_skills': 'Python, Django, JavaScript, React, REST API, SQL, PostgreSQL, Git, Docker, HTML, CSS, Node.js, AWS, CI/CD',
            'description': 'We are looking for a Full Stack Developer proficient in Python Django backend, React.js frontend, PostgreSQL database management, Docker containerization, REST API design, and CI/CD pipelines. Experience with AWS cloud deployment is preferred.',
        },
        {
            'role_title': 'Data Scientist',
            'target_skills': 'Python, Machine Learning, Deep Learning, Pandas, NumPy, Scikit-learn, TensorFlow, PyTorch, SQL, Tableau, Power BI, NLP, Statistics, Data Visualization',
            'description': 'Seeking a Data Scientist with strong Python skills, proficiency in machine learning frameworks (TensorFlow, PyTorch, Scikit-learn), NLP, statistical analysis, and data visualization tools like Tableau and Power BI.',
        },
        {
            'role_title': 'DevOps Engineer',
            'target_skills': 'Docker, Kubernetes, Terraform, AWS, Azure, CI/CD, Linux, Bash, Git, Python, Monitoring, Jenkins, Ansible',
            'description': 'We need a DevOps Engineer experienced in Docker, Kubernetes orchestration, Terraform infrastructure-as-code, AWS/Azure cloud platforms, and setting up robust CI/CD pipelines. Strong Linux and scripting skills required.',
        },
        {
            'role_title': 'Backend Developer',
            'target_skills': 'Python, Django, Flask, FastAPI, REST API, SQL, PostgreSQL, Redis, Docker, Git, Unit Testing, Microservices, Linux',
            'description': 'Looking for a Backend Developer with deep expertise in Python frameworks (Django, FastAPI), RESTful API design, PostgreSQL, Redis caching, Docker, and microservices architecture. Unit testing and Linux server experience are essential.',
        },
        {
            'role_title': 'Machine Learning Engineer',
            'target_skills': 'Python, TensorFlow, PyTorch, Machine Learning, Deep Learning, Scikit-learn, Docker, AWS, Git, MLOps, NumPy, Pandas',
            'description': 'Hiring a Machine Learning Engineer to design, build, and deploy production ML models. Must have expertise in TensorFlow or PyTorch, MLOps pipelines, AWS cloud deployment, and Python programming.',
        },
        {
            'role_title': 'Frontend Developer',
            'target_skills': 'JavaScript, TypeScript, React, Next.js, Vue.js, HTML, CSS, Tailwind, Bootstrap, REST API, Git, Figma, Responsive Design',
            'description': 'We are looking for a Frontend Developer skilled in React.js, Next.js, TypeScript, Tailwind CSS, and responsive UI design. Proficiency in REST API integration and design tools like Figma is required.',
        },
    ]

    for bm in benchmarks:
        obj, created = JobBenchmark.objects.get_or_create(
            role_title=bm['role_title'],
            defaults={
                'target_skills': bm['target_skills'],
                'description': bm['description'],
            }
        )
        if created:
            print(f"  [+] Job benchmark created: {obj.role_title}")

    # 4. Seed Sample Resume Analysis Records for demo user
    sample_analyses = [
        {
            'filename': 'john_doe_resume.pdf',
            'target_job_title': 'Full Stack Developer',
            'overall_score': 78,
            'contact_score': 100,
            'formatting_score': 84,
            'skill_match_score': 74,
            'impact_score': 60,
            'extracted_email': 'john.doe@email.com',
            'extracted_phone': '+1 555-234-5678',
            'extracted_links': 'github.com/johndoe, linkedin.com/in/johndoe',
            'detected_skills': ['Python', 'Django', 'JavaScript', 'React', 'SQL', 'Git', 'Docker', 'HTML', 'CSS', 'REST API'],
            'matched_skills': ['Python', 'Django', 'JavaScript', 'React', 'SQL', 'Git', 'Docker'],
            'missing_skills': ['Next.js', 'AWS', 'CI/CD', 'PostgreSQL'],
            'suggestions': [
                'Add AWS or cloud deployment experience to strengthen your profile.',
                'Include CI/CD pipeline setup in your project descriptions.',
                'Quantify achievements: e.g. "Reduced API response time by 40%".',
                'Mention PostgreSQL specifically in your skills section.',
            ],
            'raw_text': 'John Doe | john.doe@email.com | +1 555-234-5678 | github.com/johndoe\nFull Stack Developer with 3 years of experience. Skills: Python, Django, JavaScript, React, SQL, Git, Docker, HTML, CSS, REST API. Built e-commerce platforms and REST APIs serving 10,000 users.',
        },
        {
            'filename': 'sarah_dev_resume.docx',
            'target_job_title': 'Data Scientist',
            'overall_score': 65,
            'contact_score': 87,
            'formatting_score': 72,
            'skill_match_score': 60,
            'impact_score': 50,
            'extracted_email': 'sarah.dev@gmail.com',
            'extracted_phone': '+1 555-876-4321',
            'extracted_links': 'linkedin.com/in/sarahdev',
            'detected_skills': ['Python', 'Machine Learning', 'Pandas', 'NumPy', 'Scikit-learn', 'SQL', 'Tableau'],
            'matched_skills': ['Python', 'Machine Learning', 'Pandas', 'NumPy', 'Scikit-learn', 'SQL'],
            'missing_skills': ['TensorFlow', 'PyTorch', 'Deep Learning', 'NLP', 'Power BI'],
            'suggestions': [
                'Add TensorFlow or PyTorch framework experience to your resume.',
                'Include NLP projects to demonstrate language model skills.',
                'Use more action verbs: "Engineered", "Modeled", "Optimized".',
                'Add Power BI as an additional data visualization tool.',
                'Quantify model performance metrics (e.g. "Achieved 94% accuracy").',
            ],
            'raw_text': 'Sarah Dev | sarah.dev@gmail.com | +1 555-876-4321 | linkedin.com/in/sarahdev\nData Scientist with expertise in Python, machine learning, Pandas, NumPy, Scikit-learn. Developed predictive models for churn analysis using Random Forest and SQL-based reporting with Tableau.',
        },
    ]

    for s in sample_analyses:
        obj, created = ResumeAnalysis.objects.get_or_create(
            filename=s['filename'],
            user=demo_user,
            defaults={
                'target_job_title': s['target_job_title'],
                'overall_score': s['overall_score'],
                'contact_score': s['contact_score'],
                'formatting_score': s['formatting_score'],
                'skill_match_score': s['skill_match_score'],
                'impact_score': s['impact_score'],
                'extracted_email': s['extracted_email'],
                'extracted_phone': s['extracted_phone'],
                'extracted_links': s['extracted_links'],
                'detected_skills': s['detected_skills'],
                'matched_skills': s['matched_skills'],
                'missing_skills': s['missing_skills'],
                'suggestions': s['suggestions'],
                'raw_text': s['raw_text'],
            }
        )
        if created:
            print(f"  [+] Sample analysis created: {obj.filename} | Score: {obj.overall_score}%")

    print("[DONE] Database seeded successfully!")
    print()
    print("  Admin Login  -> http://127.0.0.1:8000/admin/  (admin / admin123)")
    print("  Demo Login   -> http://127.0.0.1:8000/accounts/login/  (demo / demo1234)")
    print("  App URL      -> http://127.0.0.1:8000/")

if __name__ == '__main__':
    seed()
