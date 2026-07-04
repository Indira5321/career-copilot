"""
orchestrator.py — Agent 6 ("the boss")
Runs the other 5 agents in the correct order, passing each agent's
output into the next agent's input. This is the agent integration layer.
"""

import json

from agents.resume_analyzer import analyze_resume
from agents.job_matcher import match_job
from agents.skill_gap import find_skill_gaps
from agents.resume_rewriter import rewrite_resume
from agents.interview_prep import prep_interview


def _safe_json_loads(text: str, fallback):
    """Try to parse JSON from an agent's response; fall back gracefully if it fails."""
    try:
        # Strip markdown code fences if the model added them anyway
        cleaned = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(cleaned)
    except Exception:
        return fallback


def run_pipeline(resume_text: str, target_role: str) -> dict:
    print("Step 1: Resume Analyzer Agent working...")
    resume_info_raw = analyze_resume(resume_text)

    print("Step 2: Job Matcher Agent working...")
    match_result = match_job(resume_info_raw, target_role)

    print("Step 3: Skill Gap Agent (RAG) working...")
    resume_info = _safe_json_loads(resume_info_raw, {})
    skills_list = resume_info.get("skills", [])
    gap_result = find_skill_gaps(skills_list, target_role)

    print("Step 4: Resume Rewriter Agent working...")
    gap_info = _safe_json_loads(gap_result, {})
    missing = gap_info.get("missing_skills", [])
    rewritten_resume = rewrite_resume(resume_text, target_role, missing)

    print("Step 5: Interview Prep Agent (RAG) working...")
    interview_questions = prep_interview(target_role)

    return {
        "resume_analysis": resume_info_raw,
        "job_match": match_result,
        "skill_gaps": gap_result,
        "rewritten_resume": rewritten_resume,
        "interview_questions": interview_questions
    }
