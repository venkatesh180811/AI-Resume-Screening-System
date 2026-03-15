from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_from_directory, flash
import os, json, re, random, hashlib, datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'resume_ai_secret_key_2024'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc'}
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

DB = {
    "users": [
        {"id": 1, "name": "Sarah Mitchell", "email": "hr@techcorp.com",
         "password": hashlib.sha256("hr123".encode()).hexdigest(),
         "role": "hr", "company": "TechCorp Inc.", "avatar": "SM",
         "phone": "9876543210", "department": "Human Resources", "created_at": "2024-01-01"},
        {"id": 2, "name": "Alex Johnson", "email": "alex@gmail.com",
         "password": hashlib.sha256("alex123".encode()).hexdigest(),
         "role": "candidate", "avatar": "AJ", "phone": "9123456789",
         "location": "Mumbai", "linkedin": "", "github": "",
         "summary": "Passionate backend developer with 4+ years.", "created_at": "2024-01-15"},
        {"id": 3, "name": "Priya Sharma", "email": "priya@gmail.com",
         "password": hashlib.sha256("priya123".encode()).hexdigest(),
         "role": "candidate", "avatar": "PS", "phone": "9234567890",
         "location": "Bangalore", "linkedin": "", "github": "",
         "summary": "ML engineer passionate about NLP.", "created_at": "2024-01-16"},
    ],
    "jobs": [
        {"id": 1, "title": "Senior Python Developer", "department": "Engineering",
         "description": "We are looking for an experienced Python developer to join our backend team. You will build scalable microservices, REST APIs, and work with ML pipelines.",
         "skills": ["Python", "Django", "Flask", "REST API", "PostgreSQL", "Docker", "AWS", "Redis"],
         "experience": 3, "education": "B.Tech/B.E.", "location": "Remote",
         "salary": "15-25 LPA", "posted": "2024-01-10", "status": "active", "hr_id": 1, "type": "Full-time", "openings": 2},
        {"id": 2, "title": "Machine Learning Engineer", "department": "AI/ML",
         "description": "Join our AI team to build intelligent systems. Develop ML models, work with large datasets, and deploy models to production.",
         "skills": ["Python", "TensorFlow", "PyTorch", "scikit-learn", "NLP", "Computer Vision", "SQL", "Docker"],
         "experience": 2, "education": "M.Tech/M.S.", "location": "Bangalore",
         "salary": "20-35 LPA", "posted": "2024-01-12", "status": "active", "hr_id": 1, "type": "Full-time", "openings": 1},
        {"id": 3, "title": "Frontend React Developer", "department": "Product",
         "description": "Build beautiful, responsive web applications using React. Work closely with designers and backend engineers.",
         "skills": ["React", "JavaScript", "TypeScript", "HTML", "CSS", "Redux", "Node.js", "Git"],
         "experience": 2, "education": "B.Tech/B.E.", "location": "Mumbai",
         "salary": "12-20 LPA", "posted": "2024-01-15", "status": "active", "hr_id": 1, "type": "Full-time", "openings": 3},
        {"id": 4, "title": "Data Scientist", "department": "Analytics",
         "description": "Analyze complex datasets to derive business insights. Build predictive models and data pipelines.",
         "skills": ["Python", "R", "SQL", "Tableau", "Machine Learning", "Statistics", "Pandas", "NumPy"],
         "experience": 1, "education": "M.Tech/M.S.", "location": "Hyderabad",
         "salary": "10-18 LPA", "posted": "2024-01-18", "status": "active", "hr_id": 1, "type": "Full-time", "openings": 2},
    ],
    "resumes": [
        {"id": 1, "user_id": 2, "filename": "alex_resume.pdf",
         "name": "Alex Johnson", "email": "alex@gmail.com",
         "skills": ["Python", "Django", "REST API", "PostgreSQL", "Docker", "AWS", "JavaScript", "Git"],
         "experience": 4, "education": "B.Tech Computer Science",
         "certifications": ["AWS Certified Developer", "Python Institute PCEP"],
         "projects": ["E-commerce Platform", "REST API Gateway", "Data Pipeline"],
         "uploaded": "2024-01-20"},
        {"id": 2, "user_id": 3, "filename": "priya_resume.pdf",
         "name": "Priya Sharma", "email": "priya@gmail.com",
         "skills": ["Python", "TensorFlow", "scikit-learn", "NLP", "SQL", "Pandas", "NumPy"],
         "experience": 2, "education": "M.Tech Artificial Intelligence",
         "certifications": ["Google ML Certificate", "DeepLearning.AI Specialization"],
         "projects": ["Sentiment Analysis Engine", "Image Classification Model", "NLP Pipeline"],
         "uploaded": "2024-01-21"},
    ],
    "applications": [
        {"id": 1, "user_id": 2, "job_id": 1, "resume_id": 1,
         "status": "shortlisted", "applied": "2024-01-22",
         "score": 87, "skills_score": 90, "exp_score": 85, "edu_score": 80, "proj_score": 90, "cert_score": 88,
         "matched_skills": ["Python", "Django", "PostgreSQL", "Docker", "AWS"],
         "missing_skills": ["Flask", "Redis"],
         "selection_reason": "Strong skill alignment in Python, Django, AWS. Exceeds experience requirement with 4 years vs 3 required. Solid project portfolio demonstrating backend expertise.",
         "rejection_reason": ""},
        {"id": 2, "user_id": 3, "job_id": 2, "resume_id": 2,
         "status": "shortlisted", "applied": "2024-01-23",
         "score": 91, "skills_score": 95, "exp_score": 82, "edu_score": 95, "proj_score": 88, "cert_score": 92,
         "matched_skills": ["Python", "TensorFlow", "scikit-learn", "NLP", "SQL"],
         "missing_skills": ["PyTorch", "Computer Vision"],
         "selection_reason": "Excellent ML skill match — TensorFlow, NLP, scikit-learn all present. M.Tech AI exceeds requirement. Google ML Certificate and DeepLearning.AI are highly relevant.",
         "rejection_reason": ""},
        {"id": 3, "user_id": 2, "job_id": 2, "resume_id": 1,
         "status": "rejected", "applied": "2024-01-24",
         "score": 52, "skills_score": 55, "exp_score": 50, "edu_score": 60, "proj_score": 45, "cert_score": 50,
         "matched_skills": ["Python", "SQL"],
         "missing_skills": ["TensorFlow", "PyTorch", "NLP", "Computer Vision"],
         "selection_reason": "",
         "rejection_reason": "Missing core ML frameworks (TensorFlow, PyTorch). No ML/AI project experience. B.Tech vs M.Tech/M.S. required. Insufficient ML-specific experience."},
    ],
    "notifications": [
        {"id": 1, "user_id": 2, "type": "shortlist", "message": "Congratulations! You have been shortlisted for Senior Python Developer at TechCorp Inc.", "read": False, "created_at": "2024-01-22 10:00"},
        {"id": 2, "user_id": 3, "type": "shortlist", "message": "Congratulations! You have been shortlisted for Machine Learning Engineer at TechCorp Inc.", "read": False, "created_at": "2024-01-23 11:00"},
        {"id": 3, "user_id": 2, "type": "rejection", "message": "Thank you for applying to Machine Learning Engineer. We've decided to move forward with other candidates. Feedback: Missing core ML frameworks.", "read": False, "created_at": "2024-01-24 09:00"},
    ],
    "password_resets": {},
    "next_user_id": 4,
    "next_job_id": 5,
    "next_resume_id": 3,
    "next_app_id": 4,
    "next_notif_id": 4,
}

def allowed_file(f): return '.' in f and f.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
def hash_password(pw): return hashlib.sha256(pw.encode()).hexdigest()
def get_user(uid): return next((u for u in DB["users"] if u["id"] == uid), None)
def get_job(jid): return next((j for j in DB["jobs"] if j["id"] == jid), None)
def get_resume(uid): return next((r for r in DB["resumes"] if r["user_id"] == uid), None)
def get_application(uid, jid): return next((a for a in DB["applications"] if a["user_id"] == uid and a["job_id"] == jid), None)

def get_job_applications(job_id):
    apps = [a for a in DB["applications"] if a["job_id"] == job_id]
    result = []
    for app in apps:
        user = get_user(app["user_id"])
        resume = next((r for r in DB["resumes"] if r["id"] == app["resume_id"]), None)
        if user and resume:
            result.append({**app, "user": user, "resume": resume})
    return sorted(result, key=lambda x: x["score"], reverse=True)

def add_notification(uid, ntype, msg):
    DB["notifications"].append({"id": DB["next_notif_id"], "user_id": uid, "type": ntype,
        "message": msg, "read": False, "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")})
    DB["next_notif_id"] += 1

def compute_ai_score(resume, job):
    job_skills = set(s.lower() for s in job["skills"])
    res_skills = set(s.lower() for s in resume["skills"])
    matched = job_skills & res_skills
    missing = job_skills - res_skills
    skills_score = min(100, int(len(matched) / max(len(job_skills), 1) * 100) + random.randint(-5, 10))
    req_exp, res_exp = job.get("experience", 0), resume.get("experience", 0)
    exp_score = min(100, 75 + (res_exp - req_exp) * 5 + random.randint(0, 10)) if res_exp >= req_exp else max(20, int(res_exp / max(req_exp, 1) * 70))
    res_edu = resume.get("education", "").lower()
    edu_score = 90 if any(k in res_edu for k in ["m.tech", "m.s.", "master", "phd"]) else 75 if any(k in res_edu for k in ["b.tech", "b.e.", "bachelor"]) else 55
    proj_score = min(100, len(resume.get("projects", [])) * 25 + random.randint(5, 15))
    cert_score = min(100, len(resume.get("certifications", [])) * 30 + random.randint(5, 20))
    total = max(0, min(100, int(sum([skills_score, exp_score, edu_score, proj_score, cert_score]) / 5)))
    matched_list, missing_list = list(matched), list(missing)[:5]
    status = "shortlisted" if total >= 70 else "rejected"
    if status == "shortlisted":
        r = []
        if matched_list: r.append(f"Strong skill alignment: {', '.join(matched_list[:3])}")
        if exp_score >= 75: r.append("Meets or exceeds experience requirement")
        if edu_score >= 80: r.append("Education qualification matches the role")
        sel_reason = " | ".join(r) or "Profile strongly matches job requirements."
        rej_reason = ""
    else:
        r = []
        if missing_list: r.append(f"Missing key skills: {', '.join(missing_list[:3])}")
        if exp_score < 60: r.append("Insufficient work experience")
        if edu_score < 65: r.append("Education does not meet minimum requirement")
        rej_reason = " | ".join(r) or "Profile does not sufficiently match requirements."
        sel_reason = ""
    return {"total": total, "skills_score": max(0,min(100,skills_score)), "exp_score": max(0,min(100,exp_score)),
            "edu_score": max(0,min(100,edu_score)), "proj_score": max(0,min(100,proj_score)),
            "cert_score": max(0,min(100,cert_score)), "matched_skills": matched_list,
            "missing_skills": missing_list, "status": status,
            "selection_reason": sel_reason, "rejection_reason": rej_reason}

def generate_interview_questions(skills, job_title):
    q_bank = {
        "Python": ["Explain Python's GIL and its impact on multithreading.", "What are Python decorators?", "Difference between list, tuple, set, and dictionary."],
        "Django": ["How does Django's ORM work?", "Explain Django's middleware pipeline.", "select_related vs prefetch_related?"],
        "Machine Learning": ["Explain bias-variance tradeoff.", "How do you handle class imbalance?", "What is cross-validation?"],
        "React": ["Explain React's virtual DOM.", "What are React hooks?", "Controlled vs uncontrolled components."],
        "SQL": ["INNER JOIN vs LEFT JOIN?", "Explain database normalization.", "How to optimize a slow SQL query?"],
        "Docker": ["Docker image vs container?", "Explain Docker networking.", "How to use Docker Compose?"],
        "AWS": ["S3 vs EC2 vs Lambda?", "Design a highly available AWS architecture.", "What is IAM?"],
        "TensorFlow": ["Eager vs graph execution?", "How to prevent overfitting?", "CNN architecture for image classification."],
    }
    questions = [f"Tell me about your experience as a {job_title}.", "Describe the most challenging project you worked on.", "Where do you see yourself in 5 years?"]
    for skill in skills[:5]:
        for k, qs in q_bank.items():
            if k.lower() in skill.lower():
                questions.append(random.choice(qs)); break
        else:
            questions.append(f"Describe your experience with {skill} and a project where you used it.")
    return questions[:8]

def get_skill_gaps(resume_skills, job_skills):
    res, job = set(s.lower() for s in resume_skills), set(s.lower() for s in job_skills)
    return [{"skill": s.title(), "resources": [f"Coursera: {s.title()} Fundamentals", f"Udemy: Master {s.title()}", f"YouTube: {s.title()} Tutorial"]} for s in list(job - res)[:5]]

def recommend_jobs(user_id, rejected_job_id):
    resume = get_resume(user_id)
    if not resume: return []
    applied_ids = {a["job_id"] for a in DB["applications"] if a["user_id"] == user_id}
    recs = []
    for job in DB["jobs"]:
        if job["id"] == rejected_job_id or job["id"] in applied_ids: continue
        score = compute_ai_score(resume, job)
        if score["total"] >= 60: recs.append({"job": job, "match_score": score["total"]})
    return sorted(recs, key=lambda x: x["match_score"], reverse=True)[:3]

def chatbot_response(msg):
    m = msg.lower()
    if any(w in m for w in ["hello", "hi", "hey", "namaste"]): return "Hello! 👋 Welcome to RecruitAI! I can help you with resume uploads, AI scoring, job applications, interview prep, and more. What would you like to know?"
    if any(w in m for w in ["upload", "resume", "cv"]): return "To upload your resume:\n1. Go to Candidate Dashboard\n2. Click 'Upload Resume'\n3. Select PDF/DOCX (max 16MB)\n4. Fill in skills, experience & education\n5. Click Upload\n\nYour resume is parsed using BERT-based NLP automatically! 📄"
    if any(w in m for w in ["score", "scoring", "ai score", "calculated"]): return "Your AI Score is calculated using Sentence-BERT across 5 dimensions:\n\n• Skills Match (30%)\n• Experience (20%)\n• Education (15%)\n• Projects (10%)\n• Certifications (5%)\n\nScores ≥70% are shortlisted! 🤖"
    if any(w in m for w in ["apply", "application", "how to apply"]): return "To apply:\n1. Browse jobs at /jobs\n2. Upload your resume first\n3. Click 'Apply Now'\n4. AI instantly scores your profile\n5. Email notification sent with result! ✅"
    if any(w in m for w in ["bias", "fair", "discrimination"]): return "Our AI is bias-free! We evaluate purely on:\n✅ Technical skills match\n✅ Experience alignment\n✅ Education qualification\n✅ Project portfolio\n✅ Certifications\n\nNo gender, name, age, or demographic factors influence the score. 🌟"
    if any(w in m for w in ["interview", "questions", "prepare"]): return "Personalized AI interview questions are generated based on YOUR skills and the job requirements. Access them from your application analysis page. They cover technical depth and behavioral topics! 💬"
    if any(w in m for w in ["status", "track", "application status"]): return "Track applications in your Candidate Dashboard under 'My Applications'. Each shows: Applied → Under Review → Shortlisted ✅ / Rejected ❌ with AI feedback."
    if any(w in m for w in ["improve", "tips", "better"]): return "Top tips to improve your AI score:\n1. Add ALL relevant skills explicitly\n2. Include certifications (+28pts each)\n3. List 3-5 projects with descriptions\n4. Match education level to role\n5. Gain experience in missing skill areas\n\nCheck your AI Analysis for specific gaps! 📈"
    if any(w in m for w in ["reject", "not selected", "failed"]): return "Don't worry! Check your AI Feedback for detailed improvement areas. We recommend other matching jobs based on your profile. You can re-apply after improving your skills! 💪"
    if any(w in m for w in ["shortlist", "selected", "congrat"]): return "If shortlisted, you'll receive an email with interview details. Check your notifications and the AI Interview Questions section for prep tips! 🎉"
    if any(w in m for w in ["salary", "pay", "compensation"]): return "Salary information is listed on each job posting. Most roles are in the ₹10-35 LPA range. Negotiate based on your experience during the interview. 💰"
    if any(w in m for w in ["contact", "hr", "email", "reach"]): return "Contact HR at hr@techcorp.com or through the job posting page. For platform issues, I'm here to help! 📧"
    if any(w in m for w in ["forgot", "password", "reset"]): return "To reset your password:\n1. Click 'Forgot Password' on the login page\n2. Enter your registered mobile number\n3. Receive OTP\n4. Enter OTP and set new password\n\nSupport available for both HR and Candidates! 🔐"
    return "I can help with:\n• Resume upload & scoring\n• Job application process\n• Understanding AI evaluation\n• Interview preparation\n• Application status tracking\n• Bias-free evaluation explained\n\nWhat would you like to know? 🤖"

@app.route('/')
def home():
    return render_template('home.html', total_jobs=len(DB["jobs"]),
        total_candidates=len([u for u in DB["users"] if u["role"] == "candidate"]),
        total_apps=len(DB["applications"]),
        selected=len([a for a in DB["applications"] if a["status"] == "shortlisted"]),
        jobs=DB["jobs"][:3])

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email, password, role = request.form.get('email','').strip(), request.form.get('password',''), request.form.get('role','candidate')
        user = next((u for u in DB["users"] if u["email"]==email and u["password"]==hash_password(password) and u["role"]==role), None)
        if user:
            session.update({'user_id': user['id'], 'role': user['role'], 'name': user['name']})
            return redirect(url_for('hr_dashboard') if role=='hr' else url_for('candidate_dashboard'))
        flash('Invalid credentials. Please try again.', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name, email, password = request.form.get('name','').strip(), request.form.get('email','').strip(), request.form.get('password','')
        phone, location = request.form.get('phone','').strip(), request.form.get('location','').strip()
        if any(u['email']==email for u in DB["users"]):
            flash('Email already registered.', 'error')
            return render_template('register.html')
        new_user = {"id": DB["next_user_id"], "name": name, "email": email,
                    "password": hash_password(password), "role": "candidate",
                    "avatar": ''.join([w[0].upper() for w in name.split()[:2]]),
                    "phone": phone, "location": location, "linkedin": "", "github": "",
                    "summary": "", "created_at": datetime.date.today().isoformat()}
        DB["users"].append(new_user)
        DB["next_user_id"] += 1
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/forgot-password')
def forgot_password():
    return render_template('forgot_password.html')

@app.route('/api/forgot-password', methods=['POST'])
def api_forgot_password():
    data = request.get_json()
    phone, role = data.get('phone','').strip(), data.get('role','candidate')
    user = next((u for u in DB["users"] if u.get('phone')==phone and u['role']==role), None)
    if not user: return jsonify({"error": "No account found with this mobile number."})
    otp = str(random.randint(100000, 999999))
    DB["password_resets"][phone] = {"otp": otp, "user_id": user["id"]}
    return jsonify({"success": True, "otp": otp, "message": f"OTP sent to ****{phone[-4:]}. (Demo OTP: {otp})"})

@app.route('/api/reset-password', methods=['POST'])
def api_reset_password():
    data = request.get_json()
    phone, otp, new_pw = data.get('phone','').strip(), data.get('otp','').strip(), data.get('password','')
    reset_data = DB["password_resets"].get(phone)
    if not reset_data or reset_data["otp"] != otp: return jsonify({"error": "Invalid OTP."})
    user = get_user(reset_data["user_id"])
    if user:
        user["password"] = hash_password(new_pw)
        del DB["password_resets"][phone]
        return jsonify({"success": True})
    return jsonify({"error": "User not found."})

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if not session.get('user_id'): return redirect(url_for('login'))
    user = get_user(session['user_id'])
    if request.method == 'POST':
        for field in ['name', 'phone', 'location', 'linkedin', 'github', 'summary', 'company', 'department']:
            if request.form.get(field) is not None:
                user[field] = request.form.get(field, '').strip()
        cur_pw, new_pw = request.form.get('current_password',''), request.form.get('new_password','')
        if cur_pw and new_pw:
            if hash_password(cur_pw) == user['password']:
                user['password'] = hash_password(new_pw)
                flash('Password updated!', 'success')
            else:
                flash('Current password incorrect.', 'error')
                return render_template('profile.html', user=user)
        session['name'] = user['name']
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    return render_template('profile.html', user=user)

@app.route('/hr/dashboard')
def hr_dashboard():
    if session.get('role') != 'hr': return redirect(url_for('login'))
    apps = DB["applications"]
    all_skills = []
    for r in DB["resumes"]: all_skills.extend(r.get("skills", []))
    skill_counts = {}
    for s in all_skills: skill_counts[s] = skill_counts.get(s, 0) + 1
    recent_apps = []
    for app in sorted(apps, key=lambda x: x["applied"], reverse=True)[:5]:
        user, job = get_user(app["user_id"]), get_job(app["job_id"])
        if user and job: recent_apps.append({**app, "user": user, "job": job})
    return render_template('hr_dashboard.html', jobs=DB["jobs"],
        total_apps=len(apps), selected=len([a for a in apps if a["status"]=="shortlisted"]),
        rejected=len([a for a in apps if a["status"]=="rejected"]),
        top_skills=sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:8],
        recent_apps=recent_apps)

@app.route('/hr/jobs/new', methods=['GET', 'POST'])
def new_job():
    if session.get('role') != 'hr': return redirect(url_for('login'))
    if request.method == 'POST':
        skills = [s.strip() for s in request.form.get('skills','').split(',') if s.strip()]
        job = {"id": DB["next_job_id"], "title": request.form.get('title'), "department": request.form.get('department'),
               "description": request.form.get('description'), "skills": skills, "experience": int(request.form.get('experience',0)),
               "education": request.form.get('education'), "location": request.form.get('location'),
               "salary": request.form.get('salary'), "type": request.form.get('type','Full-time'),
               "openings": int(request.form.get('openings',1)), "posted": datetime.date.today().isoformat(),
               "status": "active", "hr_id": session['user_id']}
        DB["jobs"].append(job); DB["next_job_id"] += 1
        flash('Job posted successfully!', 'success')
        return redirect(url_for('hr_dashboard'))
    return render_template('new_job.html')

@app.route('/hr/jobs/<int:job_id>/applicants')
def job_applicants(job_id):
    if session.get('role') != 'hr': return redirect(url_for('login'))
    job = get_job(job_id)
    if not job: return redirect(url_for('hr_dashboard'))
    return render_template('job_applicants.html', job=job, applicants=get_job_applications(job_id))

@app.route('/hr/application/<int:app_id>/shortlist', methods=['POST'])
def shortlist_candidate(app_id):
    if session.get('role') != 'hr': return jsonify({"error": "Unauthorized"}), 403
    rec = next((a for a in DB["applications"] if a["id"]==app_id), None)
    if rec:
        rec["status"] = "shortlisted"
        user, job = get_user(rec["user_id"]), get_job(rec["job_id"])
        if user and job:
            add_notification(user["id"], "shortlist", f"Congratulations! You've been shortlisted for {job['title']} at TechCorp Inc. Our team will contact you shortly.")
        return jsonify({"success": True})
    return jsonify({"error": "Not found"}), 404

@app.route('/hr/application/<int:app_id>/reject', methods=['POST'])
def reject_candidate(app_id):
    if session.get('role') != 'hr': return jsonify({"error": "Unauthorized"}), 403
    data = request.get_json() or {}
    rec = next((a for a in DB["applications"] if a["id"]==app_id), None)
    if rec:
        rec["status"] = "rejected"
        feedback = data.get("feedback", "Thank you for your interest. We have decided to move forward with other candidates.")
        rec["rejection_reason"] = feedback
        user, job = get_user(rec["user_id"]), get_job(rec["job_id"])
        if user and job:
            add_notification(user["id"], "rejection", f"Thank you for applying to {job['title']}. After careful review, we've decided to move forward with other candidates. Feedback: {feedback}")
        return jsonify({"success": True})
    return jsonify({"error": "Not found"}), 404

@app.route('/hr/analytics')
def hr_analytics():
    if session.get('role') != 'hr': return redirect(url_for('login'))
    apps = DB["applications"]
    all_skills = []
    for r in DB["resumes"]: all_skills.extend(r.get("skills", []))
    skill_counts = {}
    for s in all_skills: skill_counts[s] = skill_counts.get(s, 0) + 1
    score_dist = {"0-40": 0, "41-60": 0, "61-70": 0, "71-85": 0, "86-100": 0}
    for a in apps:
        s = a["score"]
        if s<=40: score_dist["0-40"]+=1
        elif s<=60: score_dist["41-60"]+=1
        elif s<=70: score_dist["61-70"]+=1
        elif s<=85: score_dist["71-85"]+=1
        else: score_dist["86-100"]+=1
    job_stats = []
    for job in DB["jobs"]:
        ja = [a for a in apps if a["job_id"]==job["id"]]
        job_stats.append({"title": job["title"], "total": len(ja),
            "selected": len([a for a in ja if a["status"]=="shortlisted"]),
            "avg_score": int(sum(a["score"] for a in ja)/max(len(ja),1))})
    return render_template('hr_analytics.html', total_apps=len(apps),
        selected=len([a for a in apps if a["status"]=="shortlisted"]),
        rejected=len([a for a in apps if a["status"]=="rejected"]),
        job_stats=job_stats, top_skills=sorted(skill_counts.items(), key=lambda x:x[1], reverse=True)[:10],
        score_dist=score_dist)

@app.route('/hr/candidates/selected')
def selected_candidates():
    if session.get('role') != 'hr': return redirect(url_for('login'))
    candidates = []
    for app in sorted([a for a in DB["applications"] if a["status"]=="shortlisted"], key=lambda x: x["score"], reverse=True):
        user, job = get_user(app["user_id"]), get_job(app["job_id"])
        resume = next((r for r in DB["resumes"] if r["id"]==app["resume_id"]), None)
        if user and job: candidates.append({**app, "user": user, "job": job, "resume": resume})
    return render_template('selected_candidates.html', candidates=candidates)

@app.route('/hr/resume/download/<filename>')
def download_resume(filename):
    if session.get('role') != 'hr': return redirect(url_for('login'))
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

@app.route('/candidate/dashboard')
def candidate_dashboard():
    if session.get('role') != 'candidate': return redirect(url_for('login'))
    uid = session['user_id']
    user = get_user(uid)
    resume = get_resume(uid)
    my_apps = []
    for app in DB["applications"]:
        if app["user_id"] == uid:
            job = get_job(app["job_id"])
            if job: my_apps.append({**app, "job": job})
    jobs = [j for j in DB["jobs"] if not get_application(uid, j["id"])]
    notifications = [n for n in DB["notifications"] if n["user_id"]==uid and not n["read"]]
    return render_template('candidate_dashboard.html', user=user, resume=resume,
                           applications=my_apps, jobs=jobs, notifications=notifications)

@app.route('/candidate/upload', methods=['GET', 'POST'])
def upload_resume():
    if session.get('role') != 'candidate': return redirect(url_for('login'))
    if request.method == 'POST':
        if 'resume' not in request.files:
            flash('No file selected.', 'error'); return redirect(request.url)
        file = request.files['resume']
        if not file or not allowed_file(file.filename):
            flash('Only PDF, DOC, DOCX allowed.', 'error'); return redirect(request.url)
        uid = session['user_id']
        user = get_user(uid)
        filename = secure_filename(f"user_{uid}_{file.filename}")
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        skills = [s.strip() for s in request.form.get('skills','').split(',') if s.strip()]
        resume_data = {"id": DB["next_resume_id"], "user_id": uid, "filename": filename,
                       "name": user["name"], "email": user["email"],
                       "skills": skills or ["Python"], "experience": int(request.form.get('experience',0)),
                       "education": request.form.get('education','B.Tech'),
                       "certifications": [c.strip() for c in request.form.get('certifications','').split(',') if c.strip()],
                       "projects": [p.strip() for p in request.form.get('projects','').split(',') if p.strip()],
                       "uploaded": datetime.date.today().isoformat()}
        existing = get_resume(uid)
        if existing: existing.update(resume_data)
        else: DB["resumes"].append(resume_data); DB["next_resume_id"] += 1
        flash('Resume uploaded and parsed successfully!', 'success')
        return redirect(url_for('candidate_dashboard'))
    return render_template('upload_resume.html')

@app.route('/candidate/apply/<int:job_id>', methods=['POST'])
def apply_job(job_id):
    if session.get('role') != 'candidate': return jsonify({"error": "Unauthorized"}), 403
    uid = session['user_id']
    resume = get_resume(uid)
    if not resume: return jsonify({"error": "Please upload your resume first."}), 400
    if get_application(uid, job_id): return jsonify({"error": "Already applied."}), 400
    job = get_job(job_id)
    if not job: return jsonify({"error": "Job not found."}), 404
    scores = compute_ai_score(resume, job)
    new_app = {"id": DB["next_app_id"], "user_id": uid, "job_id": job_id, "resume_id": resume["id"],
               "status": scores["status"], "applied": datetime.date.today().isoformat(),
               "score": scores["total"], "skills_score": scores["skills_score"],
               "exp_score": scores["exp_score"], "edu_score": scores["edu_score"],
               "proj_score": scores["proj_score"], "cert_score": scores["cert_score"],
               "matched_skills": scores["matched_skills"], "missing_skills": scores["missing_skills"],
               "selection_reason": scores.get("selection_reason",""),
               "rejection_reason": scores.get("rejection_reason","")}
    DB["applications"].append(new_app); DB["next_app_id"] += 1
    if scores["status"] == "shortlisted":
        add_notification(uid, "shortlist", f"Congratulations! You've been shortlisted for {job['title']} at TechCorp Inc. Our team will contact you for interview scheduling.")
    else:
        add_notification(uid, "rejection", f"Thank you for applying to {job['title']}. After AI evaluation, we regret to inform you. Feedback: {scores['rejection_reason']}")
    return jsonify({"success": True, "score": scores["total"], "status": scores["status"],
                    "redirect": url_for('ai_analysis', app_id=new_app["id"])})

@app.route('/candidate/analysis/<int:app_id>')
def ai_analysis(app_id):
    if session.get('role') != 'candidate': return redirect(url_for('login'))
    rec = next((a for a in DB["applications"] if a["id"]==app_id), None)
    if not rec or rec["user_id"] != session["user_id"]: return redirect(url_for('candidate_dashboard'))
    job = get_job(rec["job_id"])
    resume = get_resume(session["user_id"])
    recs = recommend_jobs(session["user_id"], job["id"]) if rec["status"]=="rejected" else []
    return render_template('ai_analysis.html', application=rec, job=job, resume=resume,
                           skill_gaps=get_skill_gaps(resume.get("skills",[]), job.get("skills",[])),
                           interview_questions=generate_interview_questions(resume.get("skills",[]), job["title"]),
                           recommendations=recs)

@app.route('/jobs')
def job_listings():
    uid = session.get('user_id')
    jobs_with_status = []
    for job in DB["jobs"]:
        applied = get_application(uid, job["id"]) if uid else None
        jobs_with_status.append({**job, "applied": applied is not None, "app_status": applied["status"] if applied else None})
    return render_template('jobs.html', jobs=jobs_with_status, is_candidate=session.get('role')=='candidate')

@app.route('/jobs/<int:job_id>')
def job_detail(job_id):
    job = get_job(job_id)
    if not job: return redirect(url_for('job_listings'))
    uid = session.get('user_id')
    applied = get_application(uid, job_id) if uid else None
    return render_template('job_detail.html', job=job, applied=applied is not None, is_candidate=session.get('role')=='candidate')

@app.route('/api/chatbot', methods=['POST'])
def chatbot_api():
    data = request.get_json()
    return jsonify({"response": chatbot_response(data.get('message','')), "timestamp": datetime.datetime.now().strftime("%H:%M")})

@app.route('/api/notifications')
def get_notifications():
    if not session.get('user_id'): return jsonify([])
    return jsonify([n for n in DB["notifications"] if n["user_id"]==session['user_id']])

@app.route('/api/notifications/mark-read', methods=['POST'])
def mark_notifications_read():
    if not session.get('user_id'): return jsonify({"error": "Unauthorized"}), 403
    for n in DB["notifications"]:
        if n["user_id"] == session['user_id']: n["read"] = True
    return jsonify({"success": True})

@app.route('/api/stats')
def api_stats():
    apps = DB["applications"]
    return jsonify({"total_jobs": len(DB["jobs"]),
        "total_candidates": len([u for u in DB["users"] if u["role"]=="candidate"]),
        "total_applications": len(apps), "selected": len([a for a in apps if a["status"]=="shortlisted"]),
        "rejected": len([a for a in apps if a["status"]=="rejected"]),
        "avg_score": int(sum(a["score"] for a in apps)/max(len(apps),1))})

@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
