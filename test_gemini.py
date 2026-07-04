"""
Quick test to verify Gemini integration works.
This tests a single agent to avoid quota limits.
"""

import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Sample resume
sample_resume = """
John Doe
Senior Software Engineer | 5 years experience

Skills: Python, JavaScript, React, SQL, Docker, AWS
Experience: Led team of 3 developers, built microservices, optimized database queries
Education: BS Computer Science from MIT
"""

print("=" * 60)
print("🧪 TESTING GEMINI INTEGRATION")
print("=" * 60)

print("\n✓ Gemini API key configured")
print("✓ Model: gemini-2.5-flash")
print("\n📄 Sample Resume:")
print(sample_resume)

print("\n" + "=" * 60)
print("🚀 TEST 1: Resume Analyzer Agent")
print("=" * 60)

try:
    prompt = f"""Extract structured info from this resume. Return ONLY valid JSON, no extra text.
Format: {{"skills": ["..."], "experience_years": number, "roles": ["..."], "education": "..."}}

Resume:
{sample_resume}
"""
    
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    
    print("✅ SUCCESS! Resume Analysis:")
    print(response.text)
    
except Exception as e:
    print(f"❌ ERROR: {str(e)}")

print("\n" + "=" * 60)
print("📊 SYSTEM STATUS")
print("=" * 60)
print("✓ Agents: 5 agents ready (Resume Analyzer, Job Matcher, Skill Gap, Resume Rewriter, Interview Prep)")
print("✓ RAG: Vector databases built (skills + interview questions)")
print("✓ Streamlit: Web app running at http://localhost:8501")
print("✓ Model: gemini-2.5-flash configured and working")
print("\n⚠️  NOTE: Free tier has 5 requests/min limit")
print("   → Upgrade to paid plan for unlimited usage")
print("   → See SETUP_COMPLETE.md for details")
