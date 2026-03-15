-- RecruitAI MySQL Schema
-- Run this to set up the production database

CREATE DATABASE IF NOT EXISTS recruitai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE recruitai;

-- ── USERS ──────────────────────────────────────────────────────────────────────
CREATE TABLE users (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    name        VARCHAR(150) NOT NULL,
    email       VARCHAR(255) UNIQUE NOT NULL,
    password    VARCHAR(64)  NOT NULL,   -- SHA-256 hex
    role        ENUM('hr','candidate') NOT NULL DEFAULT 'candidate',
    company     VARCHAR(200),
    avatar      VARCHAR(10),
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── JOBS ───────────────────────────────────────────────────────────────────────
CREATE TABLE jobs (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    hr_id       INT NOT NULL,
    title       VARCHAR(200) NOT NULL,
    department  VARCHAR(100),
    description TEXT,
    skills      TEXT,               -- JSON array stored as string
    experience  INT DEFAULT 0,
    education   VARCHAR(100),
    location    VARCHAR(150),
    salary      VARCHAR(100),
    status      ENUM('active','closed','draft') DEFAULT 'active',
    posted      DATE DEFAULT (CURRENT_DATE),
    FOREIGN KEY (hr_id) REFERENCES users(id)
);

-- ── RESUMES ────────────────────────────────────────────────────────────────────
CREATE TABLE resumes (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    user_id         INT UNIQUE NOT NULL,
    filename        VARCHAR(255),
    parsed_name     VARCHAR(150),
    parsed_email    VARCHAR(255),
    skills          TEXT,           -- JSON array
    experience      INT DEFAULT 0,
    education       VARCHAR(200),
    certifications  TEXT,           -- JSON array
    projects        TEXT,           -- JSON array
    uploaded_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- ── APPLICATIONS ───────────────────────────────────────────────────────────────
CREATE TABLE applications (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    user_id         INT NOT NULL,
    job_id          INT NOT NULL,
    resume_id       INT,
    status          ENUM('pending','under_review','shortlisted','rejected') DEFAULT 'pending',
    score           INT DEFAULT 0,
    skills_score    INT DEFAULT 0,
    exp_score       INT DEFAULT 0,
    edu_score       INT DEFAULT 0,
    proj_score      INT DEFAULT 0,
    cert_score      INT DEFAULT 0,
    matched_skills  TEXT,           -- JSON array
    missing_skills  TEXT,           -- JSON array
    applied_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_application (user_id, job_id),
    FOREIGN KEY (user_id)   REFERENCES users(id),
    FOREIGN KEY (job_id)    REFERENCES jobs(id),
    FOREIGN KEY (resume_id) REFERENCES resumes(id)
);

-- ── AI ANALYSIS ────────────────────────────────────────────────────────────────
CREATE TABLE analysis (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    application_id  INT UNIQUE NOT NULL,
    bert_score      FLOAT,
    skill_gaps      TEXT,           -- JSON: [{skill, resources[]}]
    interview_qs    TEXT,           -- JSON array of strings
    recommendations TEXT,           -- JSON: [{job_id, match_score}]
    rejection_reason TEXT,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (application_id) REFERENCES applications(id)
);

-- ── RECOMMENDATIONS ────────────────────────────────────────────────────────────
CREATE TABLE recommendations (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    user_id     INT NOT NULL,
    job_id      INT NOT NULL,
    match_score INT DEFAULT 0,
    reason      VARCHAR(500),
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (job_id)  REFERENCES jobs(id)
);

-- ── SEED DATA ──────────────────────────────────────────────────────────────────
INSERT INTO users (name, email, password, role, company, avatar) VALUES
('Sarah Mitchell', 'hr@techcorp.com',
 SHA2('hr123', 256), 'hr', 'TechCorp Inc.', 'SM');

INSERT INTO users (name, email, password, role, avatar) VALUES
('Alex Johnson', 'alex@gmail.com', SHA2('alex123', 256), 'candidate', 'AJ'),
('Priya Sharma',  'priya@gmail.com', SHA2('priya123', 256), 'candidate', 'PS');

INSERT INTO jobs (hr_id, title, department, description, skills, experience, education, location, salary) VALUES
(1, 'Senior Python Developer', 'Engineering',
 'We are looking for an experienced Python developer to join our backend team.',
 '["Python","Django","Flask","REST API","PostgreSQL","Docker","AWS","Redis"]',
 3, 'B.Tech/B.E.', 'Remote', '₹15-25 LPA'),
(1, 'Machine Learning Engineer', 'AI/ML',
 'Join our AI team to build intelligent systems and deploy models to production.',
 '["Python","TensorFlow","PyTorch","scikit-learn","NLP","Computer Vision","SQL","Docker"]',
 2, 'M.Tech/M.S.', 'Bangalore', '₹20-35 LPA');

-- ── USEFUL QUERIES ─────────────────────────────────────────────────────────────
-- Top candidates for a job (ranked by score):
-- SELECT u.name, u.email, a.score, a.status
-- FROM applications a JOIN users u ON a.user_id = u.id
-- WHERE a.job_id = 1 ORDER BY a.score DESC;

-- HR Analytics summary:
-- SELECT COUNT(*) total, SUM(status='shortlisted') selected, SUM(status='rejected') rejected,
--        ROUND(AVG(score),1) avg_score FROM applications;

-- Skill frequency across all resumes:
-- SELECT JSON_UNQUOTE(JSON_EXTRACT(skills, CONCAT('$[',n,']'))) skill, COUNT(*) cnt
-- FROM resumes CROSS JOIN (SELECT 0 n UNION SELECT 1 UNION SELECT 2 ...) nums
-- GROUP BY skill ORDER BY cnt DESC LIMIT 10;
