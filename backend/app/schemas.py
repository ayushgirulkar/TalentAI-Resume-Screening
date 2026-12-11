
from pydantic import BaseModel, Field


# Job Description Schema
class JobDescription(BaseModel):
    role: str
    required_skill: list[str] = Field(default_factory=list)
    preferred_skill: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None
    educational_qualifications: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)


# Experience Schema
class Experience(BaseModel):
    company_name: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skill_used: list[str] = Field(default_factory=list)


# Resume Schema
class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    total_experience_years: float | None = None
    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


# Matching Result Schema
class MatchResult(BaseModel):
    score: float = Field(ge=0, le=100)
    details: dict = Field(default_factory=dict)
