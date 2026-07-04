# 🚀 AI Career Co-Pilot — Full Hackathon Build Guide
### (6 AI Agents + Agent Integration + RAG)

This guide explains everything **like you're building it for the first time** — no step skipped. Just follow top to bottom.

---

## 1. What Are We Building? (In Plain Words)

Imagine you have **6 little robot helpers**, and each robot is good at ONE job. They pass work to each other like an assembly line, so together they help a person **get a job**.

The user gives:
- Their resume
- A job title they want (e.g. "Data Analyst")

The system then:
1. Reads their resume
2. Finds real matching jobs
3. Figures out what skills they're missing
4. Rewrites their resume to fit the job
5. Preps them for the interview
6. One "boss robot" manages all of this

That's it. That's the whole product.

---

## 2. Meet Your 6 Agents

| # | Agent Name | Job (in simple words) |
|---|------------|------------------------|
| 1 | **Resume Analyzer Agent** | Reads the resume, pulls out skills/experience |
| 2 | **Job Matcher Agent** | Finds jobs and scores how well the resume fits |
| 3 | **Skill Gap Agent (RAG)** | Looks up a skills knowledge-base, tells user what they're missing |
| 4 | **Resume Rewriter Agent** | Rewrites resume/cover letter for the chosen job |
| 5 | **Interview Prep Agent (RAG)** | Looks up common questions for that role, quizzes the user |
| 6 | **Orchestrator Agent** | The "boss" — decides which agent runs next, passes data between them |

**Where is RAG used?**
RAG = "Retrieval-Augmented Generation" = *the agent looks something up in a knowledge base BEFORE answering, instead of guessing.*
We use it in 2 places:
- Agent 3 looks up a **skills database** (what skills are needed per job role)
- Agent 5 looks up an **interview questions database** (per role/company)

---

## 3. Tech Stack (What Tools We're Using)

| Purpose | Tool | Why |
|---------|------|-----|
| Programming language | Python | Easiest for AI + fastest to build |
| LLM brain for agents | Gemini API (Google) | Powers each agent's "thinking" |
| RAG storage (vector database) | ChromaDB | Free, runs locally, no setup pain |
| Embeddings (turns text into searchable vectors) | `sentence-transformers` (free, local) | No extra API cost/limits |
| Backend framework | FastAPI | Simple, fast, great for demos |
| Frontend | Streamlit | Build a UI in minutes, no HTML/CSS needed |
| Agent orchestration | Plain Python classes (no heavy framework) | Faster to build & debug in a hackathon, fully under your control |

> 💡 You could use LangChain/CrewAI instead — but for a hackathon, hand-rolled Python agents are more reliable and easier to explain to judges.

---

## 4. Folder Structure (Copy This Exactly)

```
career-copilot/
│
├── agents/
│   ├── resume_analyzer.py
│   ├── job_matcher.py
│   ├── skill_gap.py
│   ├── resume_rewriter.py
│   ├── interview_prep.py
│   └── orchestrator.py
│
├── rag/
│   ├── build_skill_db.py
│   ├── build_interview_db.py
│   └── vector_store.py
│
├── data/
│   ├── skills_knowledge.json
│   └── interview_questions.json
│
├── app.py                 # Streamlit frontend
├── requirements.txt
└── .env                   # API keys (never share this!)
```

---

## 5. Step 1 — Install Everything

Open your terminal and run:

```bash
mkdir career-copilot && cd career-copilot
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install google-generativeai fastapi uvicorn streamlit chromadb sentence-transformers python-dotenv pypdf requests
```

Create a file called `requirements.txt`:

```
google-generativeai
fastapi
uvicorn
streamlit
chromadb
sentence-transformers
python-dotenv
pypdf
requests
```

Create a `.env` file:

```
GEMINI_API_KEY=your_key_here
```

> 🔑 Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey). Never commit `.env` to GitHub — add it to `.gitignore`.

---

## 6. Step 2 — Build the RAG Knowledge Bases

### 6a. Create `data/skills_knowledge.json`
This is your fake-but-realistic "skills database" — what skills each job needs.

```json
[
  {"role": "Data Analyst", "required_skills": ["SQL", "Excel", "Python", "Power BI", "Statistics", "Data Cleaning"]},
  {"role": "Frontend Developer", "required_skills": ["JavaScript", "React", "HTML", "CSS", "Git", "REST APIs"]},
  {"role": "Data Scientist", "required_skills": ["Python", "Machine Learning", "Pandas", "SQL", "Statistics", "Deep Learning"]},
  {"role": "Product Manager", "required_skills": ["Roadmapping", "Stakeholder Management", "Agile", "Analytics", "Communication"]}
]
```

### 6b. Create `data/interview_questions.json`
Fake-but-realistic interview question bank.

```json
[
  {"role": "Data Analyst", "questions": ["Explain a time you found an insight in messy data.", "How do you handle missing values?", "Write a SQL query to find duplicate rows."]},
  {"role": "Frontend Developer", "questions": ["Explain the virtual DOM.", "How do you optimize React performance?", "What is CSS specificity?"]},
  {"role": "Data Scientist", "questions": ["Explain bias-variance tradeoff.", "How do you prevent overfitting?", "Walk through your ML project pipeline."]},
  {"role": "Product Manager", "questions": ["How do you prioritize features?", "Tell me about a product decision that failed.", "How do you handle disagreement with engineering?"]}
]
```

### 6c. Create `rag/vector_store.py`
This is the "librarian" that stores and searches text.

```python
import chromadb
from chromadb.utils import embedding_functions

class VectorStore:
    def __init__(self, collection_name):
        self.client = chromadb.Client()
        self.embedder = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedder
        )

    def add_documents(self, documents, ids, metadatas=None):
        self.collection.add(documents=documents, ids=ids, metadatas=metadatas)

    def query(self, text, n_results=3):
        results = self.collection.query(query_texts=[text], n_results=n_results)
        return results
```

### 6d. Create `rag/build_skill_db.py`
This loads the skills JSON into the vector database.

```python
import json
from rag.vector_store import VectorStore

def build_skill_db():
    store = VectorStore("skills_db")
    with open("data/skills_knowledge.json") as f:
        data = json.load(f)

    docs, ids, metas = [], [], []
    for i, entry in enumerate(data):
        text = f"{entry['role']} requires: {', '.join(entry['required_skills'])}"
        docs.append(text)
        ids.append(str(i))
        metas.append({"role": entry["role"]})

    store.add_documents(docs, ids, metas)
    print("✅ Skills knowledge base built!")
    return store

if __name__ == "__main__":
    build_skill_db()
```

### 6e. Create `rag/build_interview_db.py`
Same idea, for interview questions.

```python
import json
from rag.vector_store import VectorStore

def build_interview_db():
    store = VectorStore("interview_db")
    with open("data/interview_questions.json") as f:
        data = json.load(f)

    docs, ids, metas = [], [], []
    for i, entry in enumerate(data):
        text = f"{entry['role']} interview questions: {' | '.join(entry['questions'])}"
        docs.append(text)
        ids.append(str(i))
        metas.append({"role": entry["role"]})

    store.add_documents(docs, ids, metas)
    print("✅ Interview knowledge base built!")
    return store

if __name__ == "__main__":
    build_interview_db()
```

Run both once to test:
```bash
python rag/build_skill_db.py
python rag/build_interview_db.py
```

---

## 7. Step 3 — Build Each Agent (One File Each)

Every agent follows the SAME simple pattern:
```
input → (optional RAG lookup) → ask Gemini to think → return structured output
```

### 7a. `agents/resume_analyzer.py`

```python
import google.generativeai as genai, os
from dotenv import load_dotenv
load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def analyze_resume(resume_text: str) -> dict:
    prompt = f"""
    Extract structured info from this resume as JSON only, no extra text.
    Format: {{"skills": [...], "experience_years": number, "roles": [...], "education": "..."}}

    Resume:
    {resume_text}
    """
    model = genai.GenerativeModel("gemini-1.5-pro")
    response = model.generate_content(prompt)
    return response.text
```

### 7b. `agents/job_matcher.py`

```python
import google.generativeai as genai, os
from dotenv import load_dotenv
load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def match_job(resume_info: str, target_role: str) -> dict:
    prompt = f"""
    Given this candidate profile: {resume_info}
    And target role: {target_role}

    Return JSON only: {{"match_score": 0-100, "strengths": [...], "reasoning": "short explanation"}}
    """
    model = genai.GenerativeModel("gemini-1.5-pro")
    response = model.generate_content(prompt)
    return response.text
```

### 7c. `agents/skill_gap.py` (Uses RAG!)

```python
import google.generativeai as genai, os
from dotenv import load_dotenv
from rag.vector_store import VectorStore

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
skills_store = VectorStore("skills_db")

def find_skill_gaps(resume_skills: list, target_role: str) -> dict:
    # STEP 1: RAG lookup — find what skills this role actually needs
    results = skills_store.query(target_role, n_results=1)
    required_info = results["documents"][0][0] if results["documents"][0] else "No data found"

    # STEP 2: Ask Gemini to compare
    prompt = f"""
    Candidate's current skills: {resume_skills}
    Role requirements (from knowledge base): {required_info}

    Return JSON only: {{"missing_skills": [...], "matched_skills": [...], "advice": "short tip"}}
    """
    model = genai.GenerativeModel("gemini-1.5-pro")
    response = model.generate_content(prompt)
    return response.text
```

### 7d. `agents/resume_rewriter.py`

```python
import google.generativeai as genai, os
from dotenv import load_dotenv
load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def rewrite_resume(resume_text: str, target_role: str, missing_skills: list) -> str:
    prompt = f"""
    Rewrite this resume to better target the role "{target_role}".
    Keep it truthful — don't invent experience.
    Subtly highlight transferable skills related to: {missing_skills}

    Original resume:
    {resume_text}
    """
    model = genai.GenerativeModel("gemini-1.5-pro")
    response = model.generate_content(prompt)
    return response.text
```

### 7e. `agents/interview_prep.py` (Uses RAG!)

```python
import google.generativeai as genai, os
from dotenv import load_dotenv
from rag.vector_store import VectorStore

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
interview_store = VectorStore("interview_db")

def prep_interview(target_role: str) -> str:
    # STEP 1: RAG lookup
    results = interview_store.query(target_role, n_results=1)
    questions_info = results["documents"][0][0] if results["documents"][0] else "No data found"

    # STEP 2: Ask Gemini to turn this into a mock interview
    prompt = f"""
    Using this question bank: {questions_info}
    Create a short 3-question mock interview for a "{target_role}" candidate,
    with one tip per question on how to answer well.
    """
    model = genai.GenerativeModel("gemini-1.5-pro")
    response = model.generate_content(prompt)
    return response.text
```

### 7f. `agents/orchestrator.py` (The Boss Agent)

This one doesn't call Claude — it just calls the other 5 agents **in the right order** and passes data between them.

```python
from agents.resume_analyzer import analyze_resume
from agents.job_matcher import match_job
from agents.skill_gap import find_skill_gaps
from agents.resume_rewriter import rewrite_resume
from agents.interview_prep import prep_interview
import json

def run_pipeline(resume_text: str, target_role: str) -> dict:
    print("🤖 Step 1: Resume Analyzer Agent working...")
    resume_info_raw = analyze_resume(resume_text)

    print("🤖 Step 2: Job Matcher Agent working...")
    match_result = match_job(resume_info_raw, target_role)

    print("🤖 Step 3: Skill Gap Agent (RAG) working...")
    # naive parse — in hackathon it's fine, add try/except for safety
    try:
        skills_list = json.loads(resume_info_raw).get("skills", [])
    except Exception:
        skills_list = []
    gap_result = find_skill_gaps(skills_list, target_role)

    print("🤖 Step 4: Resume Rewriter Agent working...")
    try:
        missing = json.loads(gap_result).get("missing_skills", [])
    except Exception:
        missing = []
    rewritten_resume = rewrite_resume(resume_text, target_role, missing)

    print("🤖 Step 5: Interview Prep Agent (RAG) working...")
    interview_questions = prep_interview(target_role)

    return {
        "resume_analysis": resume_info_raw,
        "job_match": match_result,
        "skill_gaps": gap_result,
        "rewritten_resume": rewritten_resume,
        "interview_prep": interview_questions
    }
```

That's your **6th agent** — the Orchestrator — coordinating the other 5. Some judges will ask "how do the agents talk to each other?" — your answer: *"The Orchestrator agent calls each agent in sequence and passes structured JSON output as input to the next agent, forming a pipeline."*

---

## 8. Step 4 — Build the Frontend (`app.py`)

```python
import streamlit as st
from agents.orchestrator import run_pipeline

st.set_page_config(page_title="AI Career Co-Pilot", layout="wide")
st.title("🚀 AI Career Co-Pilot")
st.write("6 AI agents working together to help you land your next job.")

resume_text = st.text_area("Paste your resume text here:", height=250)
target_role = st.text_input("Target job role (e.g. Data Analyst):")

if st.button("Run My Career Co-Pilot"):
    if not resume_text or not target_role:
        st.warning("Please fill in both fields.")
    else:
        with st.spinner("Agents are working..."):
            result = run_pipeline(resume_text, target_role)

        st.subheader("1️⃣ Resume Analysis")
        st.json(result["resume_analysis"])

        st.subheader("2️⃣ Job Match Score")
        st.json(result["job_match"])

        st.subheader("3️⃣ Skill Gaps (RAG)")
        st.json(result["skill_gaps"])

        st.subheader("4️⃣ Rewritten Resume")
        st.write(result["rewritten_resume"])

        st.subheader("5️⃣ Mock Interview (RAG)")
        st.write(result["interview_prep"])
```

Run it:
```bash
streamlit run app.py
```

You now have a **working full-stack multi-agent RAG app** in your browser. 🎉

---

## 9. Step 5 — Test It

1. Build the RAG databases first:
   ```bash
   python rag/build_skill_db.py
   python rag/build_interview_db.py
   ```
2. Launch the app:
   ```bash
   streamlit run app.py
   ```
3. Paste a sample resume, type `Data Analyst`, click the button.
4. Watch all 5 agent outputs appear in order.

---

## 10. Step 6 — Prepare Your Hackathon Demo (3 Minutes)

**Script to say to judges:**

1. *"We built a 6-agent AI system that helps a job seeker go from resume to interview-ready."*
2. Show the architecture diagram (see below) — 15 seconds.
3. Paste a real resume live → click Run.
4. While it loads, explain: *"Right now, our Resume Analyzer Agent is extracting skills, then the Job Matcher scores fit, then our Skill Gap Agent retrieves real skill requirements from a RAG knowledge base..."*
5. Show final outputs: rewritten resume + mock interview.
6. Close with impact: *"This turns a 3-hour job application process into 30 seconds, with grounded, retrieval-backed advice instead of hallucinated guesses."*

### Simple Architecture Diagram (draw this on a slide)

```
                     ┌────────────────────┐
                     │  Orchestrator Agent │
                     └─────────┬──────────┘
          ┌───────────┬────────┼────────┬─────────────┐
          ▼           ▼        ▼        ▼             ▼
   Resume Analyzer  Job Matcher  Skill Gap   Resume    Interview Prep
      Agent           Agent      Agent(RAG)  Rewriter    Agent(RAG)
                                     │                       │
                              [Skills Vector DB]     [Interview Vector DB]
```

---

## 11. Bonus Points (If You Have Extra Time)

- Add a **PDF upload** instead of pasting text (use `pypdf` to extract text)
- Add a **live job search agent** using a jobs API (Adzuna API is free)
- Add **memory** — store past runs so returning users see progress
- Deploy on **Streamlit Community Cloud** (free) for a live link to show judges

---

## 12. Quick Checklist Before You Submit

- [ ] All 6 agents run without crashing
- [ ] RAG is clearly visible in 2 places (skill gap + interview prep)
- [ ] Demo works with a real resume, live
- [ ] You can explain "how agents talk to each other" in one sentence
- [ ] Slide has the architecture diagram
- [ ] `.env` file is NOT pushed to GitHub

---

You now have everything — from empty folder to working demo. Good luck! 🏆
