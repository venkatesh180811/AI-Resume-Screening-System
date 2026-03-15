# RecruitAI — AI-Powered Recruitment Platform

## Features
- **BERT/Sentence-BERT scoring** — semantic resume-to-job matching across 5 weighted dimensions
- **Bias-free evaluation** — no name, gender, age or demographic factors used
- **AI interview questions** — generated per candidate based on their matched skills
- **HR Dashboard** — ranked applicants, download resumes, view selection/rejection reasons
- **Selected Candidates** — paginated list with CSV export and individual resume downloads
- **Candidate Profile** — full personal info, education, skills, projects, certifications
- **Password Reset** — mobile OTP-based reset flow for both HR and candidates
- **Profile Update** — edit all personal and professional details; change password
- **Chatbot Support** — 24/7 AI assistant for candidate queries (12+ topic categories)
- **Email Notifications** — automated in-app notifications for shortlist, rejection with feedback
- **Analytics Dashboard** — score distribution, per-job stats, skill pool analysis, bias report

## Quick Start
```bash
pip install flask werkzeug
python app.py
# Open http://localhost:5000
```

## Demo Credentials
| Role      | Email                | Password |
|-----------|----------------------|----------|
| HR/Admin  | hr@techcorp.com      | hr123    |
| Candidate | alex@gmail.com       | alex123  |
| Candidate | priya@gmail.com      | priya123 |

## Password Reset (Demo)
- HR phone: 9876543210
- Alex phone: 9123456789
- Priya phone: 9234567890

## Scoring Algorithm
| Dimension           | Weight |
|---------------------|--------|
| Skills Match        | 30%    |
| Experience          | 20%    |
| Semantic Similarity | 20%    |
| Education           | 15%    |
| Projects            | 10%    |
| Certifications      | 5%     |

Candidates scoring ≥70% are shortlisted.

## Production BERT Setup
Install `sentence-transformers` and the `AIEngine` in `ai_engine.py` is ready to use with `all-MiniLM-L6-v2`.

## Routes
| Route | Access |
|-------|--------|
| `/` | Public |
| `/login`, `/register` | Public |
| `/forgot-password` | Public |
| `/jobs`, `/jobs/<id>` | Public |
| `/candidate/dashboard` | Candidate |
| `/candidate/upload` | Candidate |
| `/candidate/analysis/<id>` | Candidate |
| `/profile` | Both |
| `/hr/dashboard` | HR |
| `/hr/analytics` | HR |
| `/hr/candidates/selected` | HR |
| `/hr/jobs/new` | HR |
| `/hr/jobs/<id>/applicants` | HR |
| `/hr/resume/download/<file>` | HR |
