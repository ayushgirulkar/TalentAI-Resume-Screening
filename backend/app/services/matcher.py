
import json
from groq import Groq
from ..schemas import JobDescription, Resume, MatchResult

model = "openai/gpt-oss-120b"


def final_score(job: JobDescription, resume: Resume, client: Groq):
    system_prompt = """
    You are an expert technical recruiter.

    Compare the candidate's resume with the job description.

    Evaluate:
    1. Required skills match
    2. Preferred skills match
    3. Relevant work experience
    4. Educational qualifications
    5. Relevant projects and responsibilities

    Give a fair score between 0 and 100.

    Return only valid JSON in this exact structure:

    {
        "score": 0,
        "details": {
            "candidate_name": "Candidate name",
            "matching_skills": [],
            "missing_important_skills": [],
            "experience_requirement_met": true,
            "final_verdict": "Short explanation of the match"
        }
    }

    IMPORTANT:
    - Do not invent candidate skills or experience.
    - Do not assume a skill is present unless supported by the resume.
    - Consider required skills more important than preferred skills.
    - Explain the score briefly in final_verdict.
    - Return a numeric score between 0 and 100.
    """

    user_prompt = f"""
    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}

    CANDIDATE RESUME:
    {resume.model_dump_json(indent=2)}

    Evaluate this candidate for the job.
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"}
    )

    answer = response.choices[0].message.content
    result_data = json.loads(answer)

    return MatchResult(**result_data)
