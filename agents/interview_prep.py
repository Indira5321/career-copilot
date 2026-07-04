"""
interview_prep.py — Agent 5 (RAG agent)
Looks up common interview questions for the target role from the vector database,
then asks Gemini to build a short mock interview with tips.
"""

from agents.gemini_client import generate_content_with_retry

INTERVIEW_FALLBACK = {
    "Data Analyst": "Sample questions: Explain a time you cleaned messy data, how do you validate analysis results, describe an impactful dashboard you built.",
    "Data Scientist": "Sample questions: Explain a machine learning model you built, how do you choose evaluation metrics, describe a data science project lifecycle.",
    "Frontend Developer": "Sample questions: How do you improve frontend performance, describe a React component architecture, how do you handle responsive layouts.",
    "Backend Developer": "Sample questions: How do you design REST APIs, explain database normalization, describe how you handle scaling and caching.",
    "DevOps Engineer": "Sample questions: How do you build CI/CD pipelines, explain infrastructure as code, describe a monitoring strategy.",
    "Product Manager": "Sample questions: How do you prioritize features, describe stakeholder communication, how do you validate product-market fit."
}


def _get_question_bank(target_role: str) -> str:
    try:
        from rag.vector_store import VectorStore
        interview_store = VectorStore("interview_db")
        results = interview_store.query(target_role, n_results=1)
        return results["documents"][0][0] if results["documents"][0] else INTERVIEW_FALLBACK.get(target_role, "General interview questions and preparation tips.")
    except Exception:
        return INTERVIEW_FALLBACK.get(target_role, "General interview questions and preparation tips.")


def prep_interview(target_role: str) -> str:
    # Step 1: RAG lookup
    questions_info = _get_question_bank(target_role)

    # Step 2: Ask Gemini to turn this into a mock interview
    prompt = f"""Using this question bank (retrieved from knowledge base): {questions_info}

Create a short 3-question mock interview for a \"{target_role}\" candidate,
with one practical tip per question on how to answer well.
"""
    return generate_content_with_retry(prompt)
