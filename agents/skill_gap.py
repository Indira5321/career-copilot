"""
skill_gap.py — Agent 3 (RAG agent)
Looks up required skills for the target role from the vector database,
then asks Gemini to compare against the candidate's current skills.
"""

from agents.gemini_client import generate_content_with_retry

SKILL_ROLE_FALLBACK = {
    "Data Analyst": "Required skills: Python, SQL, Tableau, data visualization, statistics, reporting.",
    "Data Scientist": "Required skills: Python, machine learning, statistics, data cleaning, feature engineering.",
    "Frontend Developer": "Required skills: HTML, CSS, JavaScript, React, responsive design, UI/UX.",
    "Backend Developer": "Required skills: Python, Java, REST APIs, databases, server-side architecture.",
    "DevOps Engineer": "Required skills: CI/CD, Kubernetes, Docker, cloud infrastructure, monitoring, automation.",
    "Product Manager": "Required skills: product strategy, stakeholder communication, market research, roadmap planning."
}


def _get_role_requirements(target_role: str) -> str:
    try:
        from rag.vector_store import VectorStore
        skills_store = VectorStore("skills_db")
        results = skills_store.query(target_role, n_results=1)
        return results["documents"][0][0] if results["documents"][0] else SKILL_ROLE_FALLBACK.get(target_role, "General role skills and responsibilities.")
    except Exception:
        return SKILL_ROLE_FALLBACK.get(target_role, "General role skills and responsibilities.")


def find_skill_gaps(resume_skills: list, target_role: str) -> str:
    # Step 1: RAG lookup — find what skills this role actually needs
    required_info = _get_role_requirements(target_role)

    # Step 2: Ask Gemini to compare candidate skills vs retrieved requirements
    prompt = f"""Candidate's current skills: {resume_skills}
Role requirements (retrieved from knowledge base): {required_info}

Return ONLY valid JSON, no extra text. Example: {{"missing_skills": ["..."], "matched_skills": ["..."], "advice": "short tip"}}
"""
    return generate_content_with_retry(prompt)
