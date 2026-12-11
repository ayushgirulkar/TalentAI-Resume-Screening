
import json
from groq import Groq
from ..schemas import Resume

model = "openai/gpt-oss-120b"


def parse_resume(resume_text: str, client: Groq):
    resume_schema = Resume.model_json_schema()

    system_prompt = f"""
    You are an expert resume parser.

    Extract candidate information from the resume.
    Return only valid JSON matching this schema:

    {resume_schema}

    IMPORTANT:
    - Do not return the schema itself.
    - Extract only information present in the resume.
    - Do not invent skills, experience, education, or projects.
    - If information is missing, use null for optional fields.
    - If list information is missing, return empty lists.
    - Calculate total experience only when the dates allow a reasonable estimate.
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Parse this resume:\n{resume_text}"
            }
        ],
        response_format={"type": "json_object"}
    )

    answer = response.choices[0].message.content
    resume_data = json.loads(answer)

    return Resume(**resume_data)
