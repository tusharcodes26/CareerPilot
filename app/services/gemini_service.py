from google import genai
from google.genai import types

from app.core.config import settings
from app.schemas.resume import ResumeProfile


def analyze_resume(resume_text: str) -> ResumeProfile:

    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is not configured")

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    prompt = f"""
    You are an expert resume information extraction system.

    Analyze the following resume.

    Extract only information explicitly supported
    by the resume.

    Do not invent skills, qualifications,
    experience or achievements.

    If information is unavailable, use empty
    strings or empty lists.

    Recommend suitable entry-level job roles
    based on the candidate's actual skills.

    RESUME TEXT:

    {resume_text}
    """

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ResumeProfile,
            temperature=0.1
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    return ResumeProfile.model_validate_json(
        response.text
    )