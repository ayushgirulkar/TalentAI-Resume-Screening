
import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field
from pypdf import PdfReader
from docx import Document


# ==========================================
# 1. GROQ CONFIGURATION
# ==========================================

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("GROQ_API_KEY environment variable is not set.")

client = Groq(api_key=my_api_key)

model = "openai/gpt-oss-120b"


# ==========================================
# 2. JOB DESCRIPTION
# ==========================================

job_description = """
Job Description

As an Intern Bachelors Software Eng here at Honeywell,
you will gain hands-on experience in software development,
working on real-world projects.

Responsibilities:
- Learn and apply software engineering principles.
- Participate in code reviews and contribute to software development.
- Collaborate with cross-functional teams.
- Gain exposure to different programming languages and tools.

Qualifications:
- Enrollment in a Bachelor's program in Software Engineering
  or related field.
- Basic understanding of software development principles.

WE VALUE:
- Advanced degree in Software Engineering or related field.
- Experience with Java, Python, or C++.
- Strong problem-solving skills and passion for technology.

Required Skills:
- Agile Scrum Development
- Atlassian JIRA
- C++ Programming
- Cloud Computing
- Continuous Integrations
- Docker
- Java
- Jenkins
- Linux
- Python
- Real-Time Operating Systems
- Software Design
- Software Development
- Software Testing
- Systems Integration
"""


# ==========================================
# 3. JOB DESCRIPTION PYDANTIC SCHEMA
# ==========================================

class JobDescription(BaseModel):
    role: str
    required_skill: list[str] = Field(default_factory=list)
    preferred_skill: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None
    educational_qualifications: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)


job_schema = JobDescription.model_json_schema()


# ==========================================
# 4. EXTRACT JOB DESCRIPTION INFORMATION
# ==========================================

system_prompt = f"""
You are an expert and talented HR assistant.

Your job is to analyze job descriptions and extract
structured information from them.

Return only valid JSON matching this schema:

{job_schema}

IMPORTANT:
- Do not return the schema itself.
- Do not return fields like properties, title or type.
- Fill the schema with actual information extracted
  from the job description.
- If minimum experience is not mentioned, return null.
- If information for a list is missing, return an empty list.
- Do not invent information.
"""

user_prompt = f"""
Analyze the following job description:

{job_description}
"""

messages = [
    {
        "role": "system",
        "content": system_prompt
    },
    {
        "role": "user",
        "content": user_prompt
    }
]

response_format = {
    "type": "json_object"
}

response = client.chat.completions.create(
    model=model,
    messages=messages,
    response_format=response_format
)

answer = response.choices[0].message.content

raw_json = answer

job_data = json.loads(raw_json)

job = JobDescription(**job_data)

print("\nJOB DESCRIPTION DETAILS")
print(job.model_dump_json(indent=2))

print("Minimum Experience:", job.minimum_experience)
print("Educational Qualifications:", job.educational_qualifications)


# ==========================================
# 5. RESUME PYDANTIC SCHEMAS
# ==========================================

class MatchResult(BaseModel):
    score: float
    details: dict = Field(default_factory=dict)


class Experience(BaseModel):
    company_name: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skill_used: list[str] = Field(default_factory=list)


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


resume_schema = Resume.model_json_schema()


# ==========================================
# 6. FINAL RESUME MATCHING SCORE
# ==========================================

def final_score(job, resume):

    match_schema = MatchResult.model_json_schema()

    system_prompt = f"""
    You are an expert HR recruiter.

    Compare the candidate's resume with the job description.

    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}

    CANDIDATE RESUME:
    {resume.model_dump_json(indent=2)}

    Return JSON matching this schema:

    {match_schema}

    Analyze the candidate based on:

    1. Candidate Name
    2. Matching Skills
    3. Missing Important Skills
    4. Whether Experience Requirement Is Met
    5. Overall Match Percentage Score (0 to 100)
    6. Short Final Verdict on Candidate Suitability

    IMPORTANT:
    - Give a score between 0 and 100.
    - Consider required skills more important than preferred skills.
    - Do not give credit for skills not present in the resume.
    - Do not invent experience or qualifications.
    - A fresher can be suitable for an internship.
    - Keep the response concise and easy to understand.
    - Put all evaluation details inside the details field.
    """

    message_system = {
        "role": "system",
        "content": system_prompt
    }

    message_user = {
        "role": "user",
        "content": "Evaluate this candidate and return the matching JSON."
    }

    messages = [message_system, message_user]

    response_format = {
        "type": "json_object"
    }

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format
    )

    answer = response.choices[0].message.content

    data = json.loads(answer)

    return MatchResult(**data)


# ==========================================
# 7. PARSE RESUME USING LLM
# ==========================================

def parse_resume(resume_text):

    system_prompt = f"""
    You are an expert resume parser.

    Your job is to extract structured information from resumes.

    Return only valid JSON matching this schema:

    {resume_schema}

    IMPORTANT:
    - Do not return the schema itself.
    - Do not return fields like properties, title or type.
    - Fill the schema with actual information extracted
      from the resume.
    - If information for a list is missing, return an empty list.
    - If optional information is missing, return null.
    - Do not invent information.
    """

    user_prompt = f"""
    Analyze the following resume:

    {resume_text}
    """

    message_system = {
        "role": "system",
        "content": system_prompt
    }

    message_user = {
        "role": "user",
        "content": user_prompt
    }

    messages = [message_system, message_user]

    response_format = {
        "type": "json_object"
    }

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format
    )

    answer = response.choices[0].message.content

    raw_json = answer

    resume_data = json.loads(raw_json)

    return Resume(**resume_data)


# ==========================================
# 8. READ PDF FILE
# ==========================================

def read_pdf(file_path):

    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


# ==========================================
# 9. READ DOCX FILE
# ==========================================

def read_docx(file_path):

    document = Document(file_path)

    text = ""

    for para in document.paragraphs:

        if para.text.strip():
            text += para.text + "\n"

    for table in document.tables:

        for row in table.rows:

            for cell in row.cells:

                if cell.text.strip():
                    text += cell.text + "\n"

    return text


# ==========================================
# 10. READ RESUME BASED ON EXTENSION
# ==========================================

def read_resume(file_path):

    if file_path.suffix.lower() == ".pdf":

        return read_pdf(file_path)

    elif file_path.suffix.lower() == ".docx":

        return read_docx(file_path)

    else:

        return None


# ==========================================
# 11. PROCESS ALL RESUMES
# ==========================================

resume_folder = Path("resumes")

all_results = []

if not resume_folder.exists():
    raise FileNotFoundError("Resumes folder not found.")

for file_path in resume_folder.iterdir():

    # Iterate through directory

    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue

    print(f"\nProcessing resume: {file_path.name}")

    resume_text = read_resume(file_path)

    if not resume_text or not resume_text.strip():
        print("No readable text found. Skipping resume.")
        continue

    # Parse resume
    parsed_resume = parse_resume(resume_text)

    time.sleep(5)

    # Calculate matching score
    result = final_score(job, parsed_resume)

    time.sleep(5)

    print("Candidate:", parsed_resume.name)
    print("Score:", result.score)

    print("Details:", result.details)

    all_results.append({
        "name": parsed_resume.name,
        "score": result.score,
        "details": result.details
    })


# ==========================================
# 12. SORT CANDIDATES
# ==========================================

all_results.sort(
    key=lambda candidate: candidate["score"],
    reverse=True
)


# ==========================================
# 13. TOP 2 CANDIDATES
# ==========================================

top_2 = all_results[:2]

print("\n========== TOP 2 CANDIDATES ==========")

for candidate in top_2:

    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )

    print(candidate["details"])


# ==========================================
# 14. LOWEST 2 CANDIDATES
# ==========================================

worst_2 = all_results[-2:]

print("\n========== LOWEST 2 CANDIDATES ==========")

for candidate in worst_2:

    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )

    print(candidate["details"])


print("\nTotal Resumes Processed:", len(all_results))
