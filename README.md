# TalentAI – AI-Powered Resume Screening System

An AI-powered resume screening platform that helps HR professionals shortlist and evaluate candidates efficiently by comparing multiple resumes against a given job description.

```diff
- This text will appear in red
+ This text will appear in green
```

(I will deploy it soon)

## 🚀 Overview

TalentAI is a web-based resume screening system designed for HR professionals and recruiters.

Instead of manually reading and comparing hundreds of resumes, HR professionals can simply paste a job description, upload multiple candidate resumes, and let the system analyze and rank candidates based on their suitability for the job.

The system generates a matching score, candidate ranking, and an individual summary report for each candidate, helping HR teams make faster and more informed recruitment decisions.

## ✨ Key Features

### 1. HR Authentication
- Secure HR registration and login.
- Password hashing for secure password storage.
- JWT-based authentication.
- Protected access to HR features.

### 2. Job Description Analysis
- HR can paste or enter a job description.
- AI analyzes the job description.
- Extracts important information such as:
  - Required skills
  - Preferred skills
  - Minimum experience
  - Educational qualifications
  - Job responsibilities

### 3. Multiple Resume Upload
- Upload multiple candidate resumes at once.
- Supports PDF and DOCX resume formats.
- Extracts candidate information automatically.
- Identifies skills, education, work experience, projects, and certifications.

### 4. AI-Powered Resume Screening
- Compares candidate resumes with the job description.
- Evaluates candidates based on relevant skills and experience.
- Identifies matching and missing skills.
- Calculates a job matching score for each candidate.

### 5. Candidate Ranking
- Automatically ranks candidates based on their matching scores.
- Displays candidates from highest to lowest match score.
- Helps HR professionals identify suitable candidates quickly.

### 6. Individual Candidate Summary Reports
For every screened candidate, the system provides an individual analysis containing:

- Candidate name and contact details.
- Overall matching score.
- Matching skills.
- Missing important skills.
- Experience requirement analysis.
- Candidate suitability and final verdict.

### 7. HR Dashboard
- View screened candidates.
- Compare candidate matching scores.
- Identify top-ranked candidates.
- Access individual candidate reports.

## 🔄 How It Works

1. **HR Login:** HR professional logs into the TalentAI platform.
2. **Enter Job Description:** HR pastes the job description for the required position.
3. **Upload Resumes:** HR selects and uploads multiple candidate resumes.
4. **Resume Parsing:** The system extracts candidate information from uploaded resumes.
5. **Job Analysis:** AI identifies the required skills, experience, qualifications, and responsibilities.
6. **Resume Matching:** Each resume is compared with the job requirements.
7. **Candidate Ranking:** Candidates are ranked according to their matching scores.
8. **Generate Reports:** Individual candidate summary reports are generated for HR review.

## 🛠️ Technology Stack

### Frontend
- React.js
- JavaScript
- HTML5
- CSS3
- Vite

### Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic

### Database
- MySQL

### AI Integration
- Groq API
- Large Language Models (LLMs)
- AI-based resume parsing and job description analysis

### Authentication & Security
- JWT Authentication
- Password Hashing using bcrypt
- Environment Variables for API keys and sensitive configurations

### Development Tools
- Visual Studio Code
- Git
- GitHub
- Uvicorn
- uv



## 🎯 Project Objective

The main objective of TalentAI is to simplify and improve the initial resume screening process by reducing manual effort and helping HR professionals identify candidates whose qualifications best match a job description.

It aims to make recruitment screening faster, more organized, and more efficient.

## 🔮 Future Enhancements

- Interview scheduling and candidate management.
- Downloadable PDF candidate reports.
- Advanced candidate filtering.
- Resume database and screening history.
- Email notifications for shortlisted candidates.
- Improved matching and ranking analytics.

## ⚠️ Responsible Use

TalentAI is designed to assist HR professionals during the initial screening process. AI-generated scores and summaries should be treated as decision-support information, not as the sole basis for hiring decisions. HR professionals should independently review candidate qualifications and make final recruitment decisions.

Candidate resumes contain personal information. Handle uploaded documents securely and only use them for authorized recruitment purposes.

## 👨‍💻 Author

**Ayush Girulkar**

GitHub: https://github.com/ayushgirulkar

---

⭐ If you find this project interesting, consider giving the repository a star!
