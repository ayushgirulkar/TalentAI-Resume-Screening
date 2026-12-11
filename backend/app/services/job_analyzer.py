
import json

from groq import Groq

from ..schemas import JobDescription


model = "openai/gpt-oss-120b"


def analyze_job_description(
    job_description: str,
    client: Groq
):

    job_schema = JobDescription.model_json_schema()

    system_prompt = f"""
    You are an expert HR assistant.

    Analyze job descriptions and extract structured information.

    Return only valid JSON matching this schema:

    {job_schema}

    IMPORTANT:
    - Do not return the schema itself.
    - Extract actual information only.
    - If experience is not mentioned, return null.
    - If list information is missing, return empty lists.
    - Do not invent information.
    """

    response = client.chat.completions.create(

        model=model,

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": f"""
                Analyze this job description:

                {job_description}
                """
            }
        ],

        response_format={
            "type": "json_object"
        }
    )

    answer = response.choices[0].message.content

    job_data = json.loads(answer)

    return JobDescription(**job_data)
