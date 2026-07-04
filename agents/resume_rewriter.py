"""
resume_rewriter.py — Agent 4
Rewrites the resume to better target the chosen role, without inventing experience.
"""

from agents.gemini_client import generate_content_with_retry


def rewrite_resume(resume_text: str, target_role: str, missing_skills: list) -> str:
    prompt = f"""Rewrite this resume to better target the role "{target_role}".
Keep it truthful — do not invent experience or skills the candidate doesn't have.
Where possible, highlight transferable experience related to: {missing_skills}

Original resume:
{resume_text}
"""
    return generate_content_with_retry(prompt)
