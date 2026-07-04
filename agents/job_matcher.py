"""
job_matcher.py — Agent 2
Compares candidate profile against a target role and returns a fit score.
"""

from agents.gemini_client import generate_content_with_retry


def match_job(resume_info: str, target_role: str) -> str:
    prompt = f"""Given this candidate profile: {resume_info}
And target role: {target_role}

Return ONLY valid JSON, no extra text. Example: {{"match_score": 85, "strengths": ["..."], "reasoning": "short explanation"}}
"""
    return generate_content_with_retry(prompt)
