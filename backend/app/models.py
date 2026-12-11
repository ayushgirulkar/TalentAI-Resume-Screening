
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    JSON,
    UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


# ==========================================
# 1. HR USERS TABLE
# ==========================================

class HRUser(Base):
    __tablename__ = "hr_users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(150), nullable=False)

    email = Column(String(255), unique=True, index=True, nullable=False)

    hashed_password = Column(String(255), nullable=False)

    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, server_default=func.now())

    jobs = relationship("Job", back_populates="hr_user")

    screenings = relationship("Screening", back_populates="hr_user")


# ==========================================
# 2. JOBS TABLE
# ==========================================

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)

    hr_user_id = Column(Integer, ForeignKey("hr_users.id"), nullable=False)

    role = Column(String(200), nullable=False)

    description = Column(Text, nullable=False)

    required_skills = Column(JSON)

    preferred_skills = Column(JSON)

    minimum_experience = Column(Float, nullable=True)

    educational_qualifications = Column(JSON)

    responsibilities = Column(JSON)

    created_at = Column(DateTime, server_default=func.now())

    hr_user = relationship("HRUser", back_populates="jobs")

    screenings = relationship("Screening", back_populates="job")


# ==========================================
# 3. SCREENINGS TABLE
# ==========================================

class Screening(Base):
    __tablename__ = "screenings"

    id = Column(Integer, primary_key=True, index=True)

    hr_user_id = Column(Integer, ForeignKey("hr_users.id"), nullable=False)

    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)

    total_candidates = Column(Integer, default=0)

    created_at = Column(DateTime, server_default=func.now())

    hr_user = relationship("HRUser", back_populates="screenings")

    job = relationship("Job", back_populates="screenings")

    candidates = relationship(
        "Candidate",
        back_populates="screening",
        cascade="all, delete-orphan"
    )


# ==========================================
# 4. CANDIDATES TABLE
# ==========================================

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)

    screening_id = Column(
        Integer,
        ForeignKey("screenings.id"),
        nullable=False
    )

    name = Column(String(200))

    email = Column(String(255))

    phone = Column(String(30))

    total_experience_years = Column(Float)

    resume_filename = Column(String(255))

    projects = Column(JSON)

    certifications = Column(JSON)

    created_at = Column(DateTime, server_default=func.now())

    screening = relationship("Screening", back_populates="candidates")

    skills = relationship(
        "CandidateSkill",
        back_populates="candidate",
        cascade="all, delete-orphan"
    )

    experiences = relationship(
        "Experience",
        back_populates="candidate",
        cascade="all, delete-orphan"
    )

    education = relationship(
        "Education",
        back_populates="candidate",
        cascade="all, delete-orphan"
    )

    match_result = relationship(
        "MatchResult",
        back_populates="candidate",
        uselist=False,
        cascade="all, delete-orphan"
    )


# ==========================================
# 5. CANDIDATE SKILLS TABLE
# ==========================================

class CandidateSkill(Base):
    __tablename__ = "candidate_skills"

    id = Column(Integer, primary_key=True, index=True)

    candidate_id = Column(
        Integer,
        ForeignKey("candidates.id"),
        nullable=False
    )

    skill_name = Column(String(150), nullable=False)

    candidate = relationship("Candidate", back_populates="skills")


# ==========================================
# 6. EXPERIENCE TABLE
# ==========================================

class Experience(Base):
    __tablename__ = "experiences"

    id = Column(Integer, primary_key=True, index=True)

    candidate_id = Column(
        Integer,
        ForeignKey("candidates.id"),
        nullable=False
    )

    company_name = Column(String(200))

    role = Column(String(200))

    duration = Column(String(100))

    description = Column(Text)

    skills_used = Column(JSON)

    candidate = relationship("Candidate", back_populates="experiences")


# ==========================================
# 7. EDUCATION TABLE
# ==========================================

class Education(Base):
    __tablename__ = "education"

    id = Column(Integer, primary_key=True, index=True)

    candidate_id = Column(
        Integer,
        ForeignKey("candidates.id"),
        nullable=False
    )

    qualification = Column(String(255), nullable=False)

    candidate = relationship("Candidate", back_populates="education")


# ==========================================
# 8. MATCH RESULTS TABLE
# ==========================================

class MatchResult(Base):
    __tablename__ = "match_results"

    id = Column(Integer, primary_key=True, index=True)

    candidate_id = Column(
        Integer,
        ForeignKey("candidates.id"),
        nullable=False,
        unique=True
    )

    score = Column(Float, nullable=False)

    matching_skills = Column(JSON)

    missing_important_skills = Column(JSON)

    experience_requirement_met = Column(Boolean)

    final_verdict = Column(Text)

    candidate = relationship("Candidate", back_populates="match_result")
