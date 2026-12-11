
import os

from dotenv import load_dotenv

# Load environment variables before importing authentication
load_dotenv()

from groq import Groq

from fastapi import (
    FastAPI,
    File,
    Form,
    UploadFile,
    HTTPException,
    Depends
)

from fastapi.openapi.utils import get_openapi
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session

# ==========================================
# DATABASE IMPORTS
# ==========================================

from .database import get_db

from .models import (
    HRUser,
    Job,
    Screening,
    Candidate,
    CandidateSkill,
    Experience,
    Education,
    MatchResult
)

# ==========================================
# AUTHENTICATION IMPORTS
# ==========================================

from .auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

from .auth_schemas import (
    HRSignup,
    HRLogin,
    HRResponse,
    TokenResponse
)

# ==========================================
# AI SERVICE IMPORTS
# ==========================================

from .services.document_reader import read_resume
from .services.job_analyzer import analyze_job_description
from .services.resume_parser import parse_resume
from .services.matcher import final_score


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env file.")

client = Groq(api_key=api_key)


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="AI Resume Screening System",
    description="AI-powered resume screening and candidate ranking platform"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# HOME AND HEALTH APIs
# ==========================================

@app.get("/")
def home():
    return {
        "message": "AI Resume Screening API is running!"
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy"
    }


# ==========================================
# HR SIGNUP API
# ==========================================

@app.post(
    "/api/auth/signup",
    response_model=TokenResponse
)
def signup(
    payload: HRSignup,
    db: Session = Depends(get_db)
):

    try:
        # Check existing email
        existing_user = db.query(HRUser).filter(
            HRUser.email == payload.email
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        # Hash password
        new_user = HRUser(
            full_name=payload.full_name,
            email=payload.email,
            hashed_password=hash_password(payload.password)
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        # Generate JWT
        token = create_access_token({
            "sub": str(new_user.id)
        })

        return {
            "access_token": token,
            "token_type": "bearer",
            "user": new_user
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to create HR account"
        )


# ==========================================
# HR LOGIN API
# ==========================================

@app.post(
    "/api/auth/login",
    response_model=TokenResponse
)
def login(
    payload: HRLogin,
    db: Session = Depends(get_db)
):

    user = db.query(HRUser).filter(
        HRUser.email == payload.email
    ).first()

    if not user or not user.is_active or not verify_password(
        payload.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    token = create_access_token({
        "sub": str(user.id)
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user
    }


# ==========================================
# GET LOGGED-IN HR PROFILE
# ==========================================

@app.get(
    "/api/auth/me",
    response_model=HRResponse
)
def get_my_profile(
    current_user: HRUser = Depends(get_current_user)
):
    return current_user


# ==========================================
# JOB ANALYSIS API
# ==========================================

@app.post("/api/jobs/analyze")
def analyze_job(
    job_description: str = Form(...),
    current_user: HRUser = Depends(get_current_user)
):

    try:
        job = analyze_job_description(
            job_description,
            client
        )

        return job.model_dump()

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to analyze job description"
        )


# ==========================================
# RESUME SCREENING API - MYSQL STORAGE
# ==========================================

@app.post("/api/screening/start")
async def start_screening(
    job_description: str = Form(...),
    files: list[UploadFile] = File(...),
    current_user: HRUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:

        # ----------------------------------
        # 1. Validate input
        # ----------------------------------

        if not job_description.strip():
            raise HTTPException(
                status_code=400,
                detail="Job description cannot be empty"
            )

        if not files:
            raise HTTPException(
                status_code=400,
                detail="Upload at least one resume"
            )

        # ----------------------------------
        # 2. Analyze job description using AI
        # ----------------------------------

        job_data = analyze_job_description(
            job_description,
            client
        )

        # ----------------------------------
        # 3. Save job in MySQL
        # ----------------------------------

        db_job = Job(
            hr_user_id=current_user.id,
            role=job_data.role,
            description=job_description,
            required_skills=job_data.required_skill,
            preferred_skills=job_data.preferred_skill,
            minimum_experience=job_data.minimum_experience,
            educational_qualifications=job_data.educational_qualifications,
            responsibilities=job_data.responsibilities
        )

        db.add(db_job)
        db.flush()

        # ----------------------------------
        # 4. Create screening record
        # ----------------------------------

        db_screening = Screening(
            hr_user_id=current_user.id,
            job_id=db_job.id,
            total_candidates=0
        )

        db.add(db_screening)
        db.flush()

        candidates = []

        # ----------------------------------
        # 5. Process uploaded resumes
        # ----------------------------------

        for file in files:

            filename = file.filename or ""

            if not filename.lower().endswith((".pdf", ".docx")):
                continue

            file_content = await file.read()

            if not file_content:
                continue

            resume_text = read_resume(
                filename,
                file_content
            )

            if not resume_text or not resume_text.strip():
                continue

            # Parse resume
            resume = parse_resume(
                resume_text,
                client
            )

            # Match resume with job
            match = final_score(
                job_data,
                resume,
                client
            )

            resume_data = resume.model_dump()
            match_details = match.details or {}

            # ----------------------------------
            # 6. Save candidate
            # ----------------------------------

            db_candidate = Candidate(
                screening_id=db_screening.id,
                name=resume.name,
                email=resume.email,
                phone=resume.phone,
                total_experience_years=resume.total_experience_years,
                resume_filename=filename,
                projects=resume.projects,
                certifications=resume.certifications
            )

            db.add(db_candidate)
            db.flush()

            # ----------------------------------
            # 7. Save candidate skills
            # ----------------------------------

            for skill in resume.skills:

                db.add(
                    CandidateSkill(
                        candidate_id=db_candidate.id,
                        skill_name=skill
                    )
                )

            # ----------------------------------
            # 8. Save work experience
            # ----------------------------------

            for experience in resume.experiences:

                db.add(
                    Experience(
                        candidate_id=db_candidate.id,
                        company_name=experience.company_name,
                        role=experience.role,
                        duration=experience.duration,
                        description=experience.description,
                        skills_used=experience.skill_used
                    )
                )

            # ----------------------------------
            # 9. Save education
            # ----------------------------------

            for education in resume.education:

                db.add(
                    Education(
                        candidate_id=db_candidate.id,
                        qualification=education
                    )
                )

            # ----------------------------------
            # 10. Save AI match result
            # ----------------------------------

            db.add(
                MatchResult(
                    candidate_id=db_candidate.id,
                    score=match.score,
                    matching_skills=match_details.get(
                        "matching_skills",
                        []
                    ),
                    missing_important_skills=match_details.get(
                        "missing_important_skills",
                        []
                    ),
                    experience_requirement_met=match_details.get(
                        "experience_requirement_met"
                    ),
                    final_verdict=match_details.get(
                        "final_verdict",
                        "Evaluation completed"
                    )
                )
            )

            # ----------------------------------
            # 11. Prepare frontend response
            # ----------------------------------

            candidates.append({
                "filename": filename,
                "resume": resume_data,
                "score": match.score,
                "details": match_details
            })

        # ----------------------------------
        # 12. Sort candidates by score
        # ----------------------------------

        candidates.sort(
            key=lambda candidate: candidate["score"],
            reverse=True
        )

        # ----------------------------------
        # 13. Update screening count
        # ----------------------------------

        db_screening.total_candidates = len(candidates)

        # ----------------------------------
        # 14. Commit all records
        # ----------------------------------

        db.commit()

        return {
            "job": job_data.model_dump(),
            "total_candidates": len(candidates),
            "candidates": candidates
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:

        db.rollback()

        print("SCREENING ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Resume screening failed. Check backend terminal logs."
        )


# ==========================================
# GET CANDIDATES FROM MYSQL
# HR-SPECIFIC DATA
# ==========================================

@app.get("/api/candidates")
def get_candidates(
    current_user: HRUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    candidates_db = (
        db.query(Candidate)
        .join(Screening)
        .filter(
            Screening.hr_user_id == current_user.id
        )
        .order_by(Candidate.created_at.desc())
        .all()
    )

    candidates = []

    for candidate in candidates_db:

        match = candidate.match_result

        # ----------------------------------
        # Candidate resume data
        # ----------------------------------

        resume_data = {
            "name": candidate.name,
            "email": candidate.email,
            "phone": candidate.phone,

            "total_experience_years": candidate.total_experience_years,

            "skills": [
                skill.skill_name
                for skill in candidate.skills
            ],

            "experiences": [
                {
                    "company_name": experience.company_name,
                    "role": experience.role,
                    "duration": experience.duration,
                    "description": experience.description,
                    "skill_used": experience.skills_used or []
                }
                for experience in candidate.experiences
            ],

            "education": [
                education.qualification
                for education in candidate.education
            ],

            "projects": candidate.projects or [],

            "certifications": candidate.certifications or []
        }

        # ----------------------------------
        # Match result details
        # ----------------------------------

        match_details = {
            "matching_skills": (
                match.matching_skills or []
                if match else []
            ),

            "missing_important_skills": (
                match.missing_important_skills or []
                if match else []
            ),

            "experience_requirement_met": (
                match.experience_requirement_met
                if match else None
            ),

            "final_verdict": (
                match.final_verdict
                if match else "Evaluation not available"
            )
        }

        # ----------------------------------
        # Final candidate response
        # ----------------------------------

        candidates.append({
            "id": candidate.id,
            "filename": candidate.resume_filename,
            "resume": resume_data,
            "score": match.score if match else 0,
            "details": match_details
        })

    # Highest score first
    candidates.sort(
        key=lambda candidate: candidate["score"],
        reverse=True
    )

    return {
        "total_candidates": len(candidates),
        "candidates": candidates
    }


# ==========================================
# CUSTOM OPENAPI CONFIGURATION
# ==========================================

def custom_openapi():

    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        routes=app.routes,
    )

    openapi_schema["openapi"] = "3.0.3"

    schema_name = "Body_start_screening_api_screening_start_post"

    if schema_name in openapi_schema["components"]["schemas"]:

        schema = openapi_schema["components"]["schemas"][schema_name]

        schema["properties"]["files"] = {
            "type": "array",
            "title": "Files",
            "items": {
                "type": "string",
                "format": "binary"
            }
        }

    app.openapi_schema = openapi_schema

    return app.openapi_schema


app.openapi = custom_openapi
