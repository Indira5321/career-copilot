"""
app.py
AI Career Co-Pilot
Professional Streamlit Frontend
"""

import streamlit as st
from agents.orchestrator import run_pipeline

# -------------------------------
# Page Configuration
# -------------------------------

st.set_page_config(
    page_title="AI Career Co-Pilot",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------------
# Sidebar
# -------------------------------

with st.sidebar:
    st.title("🚀 AI Career Co-Pilot")

    st.markdown("---")

    st.markdown("""
### Features

✅ Resume Analysis

✅ Job Match Score

✅ Skill Gap Detection

✅ Resume Rewriting

✅ Interview Preparation

✅ Multi-Agent AI Workflow
""")

    st.markdown("---")

    st.info(
        "Powered by CrewAI, Gemini AI, Streamlit and RAG."
    )

# -------------------------------
# Header
# -------------------------------

st.title("🚀 AI Career Co-Pilot")

st.markdown("""
### Your AI-Powered Career Assistant

Analyze your resume, discover skill gaps, rewrite your resume,
and prepare for interviews using multiple AI agents.

Simply paste your resume and choose your target job role.
""")

st.divider()

# -------------------------------
# Input Section
# -------------------------------

col1, col2 = st.columns([3,1])

with col1:

    resume_text = st.text_area(
        "📄 Paste Your Resume",
        height=350,
        placeholder="Paste your complete resume here..."
    )

with col2:

    target_role = st.text_input(
        "🎯 Target Job Role",
        placeholder="Data Scientist"
    )

    st.markdown("### Popular Roles")

    st.markdown("""
- Data Scientist

- AI Engineer

- Machine Learning Engineer

- Data Analyst

- Backend Developer

- Business Analyst
""")

    st.markdown("---")

    run = st.button(
        "🚀 Analyze My Career",
        use_container_width=True
    )

# -------------------------------
# Validation
# -------------------------------

if run:

    if not resume_text.strip():

        st.error("⚠ Please paste your resume.")

    elif not target_role.strip():

        st.error("⚠ Please enter your target role.")

    else:

        # Loading Animation

        with st.spinner("🤖 AI Agents are analyzing your profile..."):

            result = run_pipeline(
                resume_text,
                target_role
            )

        st.success("✅ Career Analysis Completed Successfully!")

        st.divider()

        # -----------------------
        # Metrics
        # -----------------------

        m1, m2, m3 = st.columns(3)

        with m1:
            st.metric("AI Agents", "6")

        with m2:
            st.metric("LLM", "Gemini")

        with m3:
            st.metric("Status", "Completed")

        st.divider()

        # -----------------------
        # Results
        # -----------------------

        with st.expander("📄 Resume Analysis", expanded=True):
            st.write(result["resume_analysis"])

        with st.expander("🎯 Job Match Score"):
            st.write(result["job_match"])

        with st.expander("📚 Skill Gap Analysis"):
            st.write(result["skill_gaps"])

        with st.expander("✍ Resume Rewriter"):
            st.write(result["rewritten_resume"])

        with st.expander("🎤 Interview Preparation"):
            st.write(result["interview_prep"])

# -------------------------------
# Footer
# -------------------------------

st.divider()

st.caption(
    "Built using CrewAI • Streamlit • Gemini AI • Retrieval-Augmented Generation (RAG)"
)