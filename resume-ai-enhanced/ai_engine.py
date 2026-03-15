"""
ai_engine.py — Production AI Engine for RecruitAI
===================================================
Drop-in replacement for the in-memory scoring in app.py.
Requires: pip install sentence-transformers spacy transformers scikit-learn

Usage:
    from ai_engine import AIEngine
    engine = AIEngine()
    result = engine.analyze(resume_dict, job_dict)
"""

import re
import json
from typing import Dict, List, Tuple


# ── Optional imports (graceful fallback) ─────────────────────────────────────
try:
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
    SENTENCE_BERT_AVAILABLE = True
except ImportError:
    SENTENCE_BERT_AVAILABLE = False
    print("[AIEngine] sentence-transformers not installed — using TF-IDF fallback")

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except (ImportError, OSError):
    SPACY_AVAILABLE = False
    print("[AIEngine] spaCy not installed — using regex fallback")


# ── Skill Taxonomy ────────────────────────────────────────────────────────────
SKILL_TAXONOMY = {
    "languages":     ["python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "ruby", "php", "swift", "kotlin", "r", "scala", "matlab"],
    "web":           ["react", "angular", "vue", "node.js", "django", "flask", "fastapi", "express", "spring", "laravel", "rails", "html", "css", "bootstrap"],
    "databases":     ["postgresql", "mysql", "mongodb", "redis", "elasticsearch", "cassandra", "oracle", "sqlite", "dynamodb", "neo4j"],
    "cloud":         ["aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible", "ci/cd", "jenkins", "github actions"],
    "ml":            ["tensorflow", "pytorch", "scikit-learn", "keras", "xgboost", "nlp", "computer vision", "bert", "gpt", "huggingface", "pandas", "numpy"],
    "data":          ["sql", "tableau", "power bi", "spark", "hadoop", "airflow", "dbt", "snowflake", "kafka", "flink"],
}

ALL_SKILLS = [skill for group in SKILL_TAXONOMY.values() for skill in group]


class AIEngine:
    """
    BERT-powered resume screening engine.
    Falls back to TF-IDF if sentence-transformers is not available.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = None
        if SENTENCE_BERT_AVAILABLE:
            try:
                self.model = SentenceTransformer(model_name)
                print(f"[AIEngine] Loaded Sentence-BERT: {model_name}")
            except Exception as e:
                print(f"[AIEngine] Could not load model: {e}")

    # ── Public API ────────────────────────────────────────────────────────────

    def analyze(self, resume: Dict, job: Dict) -> Dict:
        """Full AI analysis of a resume against a job posting."""

        # 1. Skill scoring
        job_skills  = set(s.lower() for s in job.get("skills", []))
        res_skills  = set(s.lower() for s in resume.get("skills", []))
        matched     = job_skills & res_skills
        missing     = job_skills - res_skills
        skills_score = self._skill_score(matched, job_skills)

        # 2. Semantic similarity (BERT or TF-IDF)
        semantic_score = self._semantic_similarity(
            self._resume_to_text(resume),
            self._job_to_text(job)
        )

        # 3. Experience scoring
        exp_score = self._experience_score(
            resume.get("experience", 0),
            job.get("experience", 0)
        )

        # 4. Education scoring
        edu_score = self._education_score(
            resume.get("education", ""),
            job.get("education", "")
        )

        # 5. Project scoring
        proj_score = min(100, len(resume.get("projects", [])) * 25 + 15)

        # 6. Certification scoring
        cert_score = min(100, len(resume.get("certifications", [])) * 28 + 10)

        # Weighted total
        total = int(
            skills_score   * 0.30 +
            semantic_score * 0.20 +
            exp_score      * 0.20 +
            edu_score      * 0.15 +
            proj_score     * 0.10 +
            cert_score     * 0.05
        )
        total = max(0, min(100, total))

        return {
            "total":          total,
            "skills_score":   max(0, min(100, skills_score)),
            "exp_score":      max(0, min(100, exp_score)),
            "edu_score":      max(0, min(100, edu_score)),
            "proj_score":     max(0, min(100, proj_score)),
            "cert_score":     max(0, min(100, cert_score)),
            "semantic_score": max(0, min(100, semantic_score)),
            "matched_skills": list(matched),
            "missing_skills": list(missing)[:5],
            "status":         "shortlisted" if total >= 70 else "rejected",
            "explanation":    self._explain(total, matched, missing, exp_score, edu_score),
        }

    def parse_resume_text(self, text: str) -> Dict:
        """Extract structured data from raw resume text."""
        return {
            "email":          self._extract_email(text),
            "phone":          self._extract_phone(text),
            "name":           self._extract_name(text),
            "skills":         self._extract_skills(text),
            "experience":     self._extract_experience(text),
            "education":      self._extract_education(text),
            "certifications": self._extract_certifications(text),
            "projects":       self._extract_projects(text),
        }

    def generate_interview_questions(self, skills: List[str], job_title: str) -> List[str]:
        """Generate targeted interview questions for a candidate."""
        bank = {
            "python":         ["Explain Python's GIL. When does it matter?",
                               "Difference between generators and iterators in Python.",
                               "How do you handle memory leaks in a long-running Python service?"],
            "django":         ["How does Django's ORM differ from raw SQL?",
                               "Explain the request-response lifecycle in Django.",
                               "When would you use select_related vs prefetch_related?"],
            "react":          ["Explain React's reconciliation algorithm.",
                               "When should you use useCallback vs useMemo?",
                               "How do you prevent unnecessary re-renders?"],
            "tensorflow":     ["Explain the difference between eager and graph execution.",
                               "How do you prevent overfitting in deep learning?",
                               "Describe the architecture you'd use for text classification."],
            "kubernetes":     ["What is the difference between a Deployment and a StatefulSet?",
                               "How does Kubernetes handle service discovery?",
                               "Explain the pod scheduling process."],
            "sql":            ["How would you optimize a slow query with millions of rows?",
                               "Explain the difference between clustered and non-clustered indexes.",
                               "When would you use a CTE vs a subquery?"],
            "machine learning": ["Explain bias-variance tradeoff with a real example.",
                                 "How do you handle severely imbalanced datasets?",
                                 "What cross-validation strategy would you use for time-series data?"],
        }

        questions = [
            f"Walk me through your experience as a {job_title}.",
            "Describe the most complex technical challenge you've solved.",
            "How do you stay current with evolving technologies?",
        ]

        for skill in skills[:5]:
            s = skill.lower()
            for key, qs in bank.items():
                if key in s:
                    questions.append(qs[hash(skill) % len(qs)])
                    break
            else:
                questions.append(f"Describe a project where {skill} was critical to your success.")

        return questions[:8]

    def recommend_jobs(self, resume: Dict, all_jobs: List[Dict], exclude_ids: List[int]) -> List[Dict]:
        """Return top-3 job recommendations for a candidate."""
        scored = []
        for job in all_jobs:
            if job["id"] in exclude_ids:
                continue
            result = self.analyze(resume, job)
            if result["total"] >= 55:
                scored.append({"job": job, "match_score": result["total"]})
        return sorted(scored, key=lambda x: x["match_score"], reverse=True)[:3]

    # ── Internal Methods ──────────────────────────────────────────────────────

    def _semantic_similarity(self, text1: str, text2: str) -> float:
        if self.model and SENTENCE_BERT_AVAILABLE:
            emb1 = self.model.encode([text1])
            emb2 = self.model.encode([text2])
            score = float(cosine_similarity(emb1, emb2)[0][0])
            return round(score * 100, 1)
        # TF-IDF fallback
        return self._tfidf_similarity(text1, text2)

    def _tfidf_similarity(self, text1: str, text2: str) -> float:
        """Simple word overlap similarity as fallback."""
        words1 = set(re.findall(r'\b\w+\b', text1.lower()))
        words2 = set(re.findall(r'\b\w+\b', text2.lower()))
        if not words1 or not words2:
            return 50.0
        intersection = words1 & words2
        union = words1 | words2
        jaccard = len(intersection) / len(union)
        return round(jaccard * 100 * 1.8, 1)  # scale to ~0-100

    def _skill_score(self, matched: set, job_skills: set) -> float:
        if not job_skills:
            return 70.0
        base = (len(matched) / len(job_skills)) * 100
        # Bonus for extra skills
        bonus = min(10, (len(matched) - len(job_skills)) * 2) if len(matched) > len(job_skills) else 0
        return round(base + bonus, 1)

    def _experience_score(self, candidate_exp: int, required_exp: int) -> float:
        if required_exp == 0:
            return 85.0
        ratio = candidate_exp / required_exp
        if ratio >= 1.5:   return 100.0
        if ratio >= 1.0:   return 85.0 + (ratio - 1.0) * 30
        if ratio >= 0.75:  return 65.0
        if ratio >= 0.5:   return 45.0
        return max(20.0, ratio * 60)

    def _education_score(self, candidate_edu: str, required_edu: str) -> float:
        edu = candidate_edu.lower()
        edu_rank = {
            "phd": 100, "ph.d": 100,
            "m.tech": 90, "m.s.": 90, "mtech": 90, "master": 88,
            "mca": 80, "mba": 78,
            "b.tech": 75, "b.e.": 75, "btech": 75, "bachelor": 72,
            "bca": 65, "b.sc": 62,
        }
        score = 55  # default
        for key, val in sorted(edu_rank.items(), key=lambda x: -x[1]):
            if key in edu:
                score = val
                break
        # Boost if exceeds requirement
        req = required_edu.lower()
        req_rank = next((v for k, v in edu_rank.items() if k in req), 70)
        if score >= req_rank:
            return min(100, score + 5)
        return score

    def _explain(self, total, matched, missing, exp_score, edu_score) -> str:
        reasons = []
        if total >= 70:
            if matched:
                reasons.append(f"Strong skill alignment: {', '.join(list(matched)[:3])}")
            if exp_score >= 70:
                reasons.append("Meets or exceeds experience requirement")
            if edu_score >= 75:
                reasons.append("Education qualification matches the role")
        else:
            if missing:
                reasons.append(f"Missing key skills: {', '.join(list(missing)[:3])}")
            if exp_score < 60:
                reasons.append("Insufficient work experience for this role")
            if edu_score < 65:
                reasons.append("Education does not meet the minimum requirement")
        return " | ".join(reasons) if reasons else "Profile partially matches the role requirements."

    def _resume_to_text(self, resume: Dict) -> str:
        parts = [
            resume.get("education", ""),
            " ".join(resume.get("skills", [])),
            " ".join(resume.get("projects", [])),
            " ".join(resume.get("certifications", [])),
            f"{resume.get('experience', 0)} years experience",
        ]
        return " ".join(parts)

    def _job_to_text(self, job: Dict) -> str:
        return f"{job.get('title', '')} {job.get('description', '')} {' '.join(job.get('skills', []))}"

    def _extract_email(self, text: str) -> str:
        match = re.search(r'[\w.+-]+@[\w-]+\.\w+', text)
        return match.group() if match else ""

    def _extract_phone(self, text: str) -> str:
        match = re.search(r'(\+91[\s-]?)?[6-9]\d{9}', text)
        return match.group() if match else ""

    def _extract_name(self, text: str) -> str:
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        for line in lines[:5]:
            if len(line.split()) in (2, 3) and not any(c in line for c in ['@', ':', '/', '.']):
                return line
        return lines[0] if lines else ""

    def _extract_skills(self, text: str) -> List[str]:
        found = []
        text_lower = text.lower()
        for skill in ALL_SKILLS:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found.append(skill.title())
        return list(dict.fromkeys(found))  # preserve order, deduplicate

    def _extract_experience(self, text: str) -> int:
        patterns = [
            r'(\d+)\+?\s*years?\s+(?:of\s+)?experience',
            r'experience\s*[:\-]?\s*(\d+)\+?\s*years?',
            r'(\d+)\s*yrs?\s+exp',
        ]
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return int(match.group(1))
        return 0

    def _extract_education(self, text: str) -> str:
        edu_keywords = ["b.tech", "m.tech", "btech", "mtech", "b.e.", "m.s.", "phd",
                        "bachelor", "master", "mba", "bca", "mca", "b.sc", "m.sc"]
        for line in text.split('\n'):
            line_lower = line.lower()
            if any(kw in line_lower for kw in edu_keywords):
                return line.strip()[:150]
        return ""

    def _extract_certifications(self, text: str) -> List[str]:
        cert_patterns = [
            r'(?:certified|certification|certificate)\s+[\w\s]+',
            r'aws\s+[\w\s]+(?:certified|associate|professional)',
            r'google\s+[\w\s]+(?:certificate|certification)',
            r'microsoft\s+[\w\s]+(?:certified|mcp)',
        ]
        found = []
        for pattern in cert_patterns:
            matches = re.findall(pattern, text.lower())
            found.extend(m.title().strip() for m in matches if len(m) > 5)
        return list(set(found))[:5]

    def _extract_projects(self, text: str) -> List[str]:
        projects = []
        in_projects = False
        for line in text.split('\n'):
            line = line.strip()
            if re.match(r'(?i)projects?|work\s+done|portfolio', line):
                in_projects = True
                continue
            if in_projects:
                if re.match(r'(?i)education|experience|skills|certifications|awards', line):
                    break
                if line and len(line) > 5 and not line.startswith('•') and not line.startswith('-'):
                    projects.append(line[:80])
                elif line.startswith(('•', '-', '*')):
                    projects.append(line[1:].strip()[:80])
        return projects[:5]


# ── Standalone test ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    engine = AIEngine()

    sample_resume = {
        "skills": ["Python", "Django", "PostgreSQL", "Docker", "AWS", "Redis"],
        "experience": 4,
        "education": "B.Tech Computer Science",
        "certifications": ["AWS Certified Developer"],
        "projects": ["E-commerce API", "Real-time Chat App", "Data Pipeline"],
    }

    sample_job = {
        "title": "Senior Python Developer",
        "description": "Build scalable microservices using Python, Django, and AWS cloud infrastructure.",
        "skills": ["Python", "Django", "Flask", "REST API", "PostgreSQL", "Docker", "AWS", "Redis"],
        "experience": 3,
        "education": "B.Tech/B.E.",
    }

    result = engine.analyze(sample_resume, sample_job)
    print(json.dumps(result, indent=2))

    questions = engine.generate_interview_questions(sample_resume["skills"], sample_job["title"])
    print("\nInterview Questions:")
    for i, q in enumerate(questions, 1):
        print(f"  {i}. {q}")
