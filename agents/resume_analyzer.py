"""
resume_analyzer.py — Agent 1
Reads raw resume text and extracts structured info (skills, experience, education).
"""

from agents.gemini_client import generate_content_with_retry


def analyze_resume(resume_text: str) -> str:
    prompt = f"""Extract structured info from this resume. Return ONLY valid JSON, no extra text, no markdown fences.
Format: {{"skills": ["..."], "experience_years": number, "roles": ["..."], "education": "..."}}

Resume:
{resume_text}
"""
    return generate_content_with_retry(prompt)
