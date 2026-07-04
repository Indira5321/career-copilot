"""
backend/main.py
FastAPI backend for AI Career Co-Pilot
Exposes REST APIs for all agent functions
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List
from io import BytesIO
from pypdf import PdfReader
import os
import sys
import logging
from datetime import datetime

# Load .env file if present (basic parser, avoids new dependency)
def _load_dotenv(path='.env'):
    try:
        if os.path.exists(path):
            with open(path, 'r') as fh:
                for line in fh:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    if '=' in line:
                        k, v = line.split('=', 1)
                        k = k.strip()
                        v = v.strip().strip('"').strip("'")
                        if k and k not in os.environ:
                            os.environ[k] = v
    except Exception:
        pass

# load .env early
_load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.resume_analyzer import analyze_resume
from agents.job_matcher import match_job
from agents.skill_gap import find_skill_gaps
from agents.resume_rewriter import rewrite_resume
from agents.interview_prep import prep_interview

# Lazy import orchestrator only when needed to avoid loading RAG vector stores at startup
def get_run_pipeline():
    from agents.orchestrator import run_pipeline
    return run_pipeline

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="AI Career Co-Pilot API",
    description="6-agent AI system for career guidance",
    version="1.0.0"
)

# Helper: mock pipeline when API key missing or mock mode enabled
def mock_pipeline(resume_text: str, target_role: str) -> Dict:
    """Return a deterministic mock pipeline result for local testing."""
    skills = [s.strip() for s in ['Python', 'SQL', 'Tableau', 'Data Analysis']]
    resume_analysis = {"skills": skills, "experience_years": 5, "roles": ["Data Analyst"], "education": "BSc Computer Science"}
    job_match = {"match_score": 78, "strengths": ["SQL", "Python"], "reasoning": "Good alignment on analytical skills."}
    skill_gaps = {"missing_skills": ["Machine Learning"], "matched_skills": skills, "advice": "Learn basic ML concepts and practice with projects."}
    rewritten = "Experienced Data Analyst with 5 years of experience in Python, SQL, and Tableau. Focused on data-driven insights and visualization."
    interview_questions = ["Explain a time you improved a data pipeline.", "How do you validate data quality?"]
    return {
        "resume_analysis": resume_analysis,
        "job_match": job_match,
        "skill_gaps": skill_gaps,
        "rewritten_resume": rewritten,
        "interview_questions": interview_questions
    }

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (change in production)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== Request/Response Models ====================

class ResumeAnalysisRequest(BaseModel):
    resume_text: str

class JobMatchRequest(BaseModel):
    resume_info: str
    target_role: str

class SkillGapRequest(BaseModel):
    resume_skills: List[str]
    target_role: str

class ResumeRewriteRequest(BaseModel):
    resume_text: str
    target_role: str
    missing_skills: List[str]

class InterviewPrepRequest(BaseModel):
    target_role: str

class PipelineRequest(BaseModel):
    resume_text: str
    target_role: str

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str

class PipelineResponse(BaseModel):
    resume_analysis: str
    job_match: str
    skill_gaps: str
    rewritten_resume: str
    interview_questions: str
    processing_time: float

# ==================== Health & Status Endpoints ====================

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/api/models")
async def list_models():
    """List available Gemini models"""
    return {
        "models": [
            "gemini-2.5-flash",
            "gemini-2.5-pro",
            "gemini-2.0-flash",
        ],
        "active": "gemini-2.5-flash",
        "rate_limit": "5 requests/minute (free tier)",
        "upgrade_url": "https://ai.google.dev/pricing"
    }

# ==================== Individual Agent Endpoints ====================

@app.post("/api/agents/analyze-resume")
async def api_analyze_resume(request: ResumeAnalysisRequest = None, resume_file: UploadFile = File(None)):
    """Resume Analyzer Agent - Extract skills and experience"""
    try:
        logger.info("Analyzing resume...")
        text = None
        if resume_file is not None:
            # Read uploaded file and extract text (PDF or plain text)
            content = await resume_file.read()
            filename = resume_file.filename or ''
            if resume_file.content_type == 'application/pdf' or filename.lower().endswith('.pdf'):
                try:
                    reader = PdfReader(BytesIO(content))
                    pages = [p.extract_text() or '' for p in reader.pages]
                    text = '\n'.join(pages)
                except Exception:
                    text = content.decode(errors='ignore')
            else:
                try:
                    text = content.decode('utf-8', errors='ignore')
                except Exception:
                    text = str(content)
        else:
            if request is None or not getattr(request, 'resume_text', None):
                raise HTTPException(status_code=400, detail='No resume text or file provided')
            text = request.resume_text

        # If mock mode or no GEMINI key, return mock analysis
        use_mock = os.getenv('USE_MOCK', 'false').lower() in ('1', 'true', 'yes')
        gemini_key = os.getenv('GEMINI_API_KEY')
        if use_mock or not gemini_key:
            logger.info('Using MOCK resume analysis')
            result = {
                "skills": ["Python", "SQL", "Tableau"],
                "experience_years": 5,
                "roles": ["Data Analyst"],
                "education": "BSc Computer Science"
            }
        else:
            result = analyze_resume(text)
        return {
            "success": True,
            "agent": "Resume Analyzer",
            "data": result
        }
    except Exception as e:
        logger.error(f"Resume analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Resume analysis failed: {str(e)}")

@app.post("/api/agents/match-job")
async def api_match_job(request: JobMatchRequest):
    """Job Matcher Agent - Score candidate fit for role"""
    try:
        logger.info(f"Matching against role: {request.target_role}")
        result = match_job(request.resume_info, request.target_role)
        return {
            "success": True,
            "agent": "Job Matcher",
            "target_role": request.target_role,
            "data": result
        }
    except Exception as e:
        logger.error(f"Job matching error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Job matching failed: {str(e)}")

@app.post("/api/agents/skill-gaps")
async def api_skill_gaps(request: SkillGapRequest):
    """Skill Gap Agent - Find missing skills for target role"""
    try:
        logger.info(f"Finding skill gaps for: {request.target_role}")
        result = find_skill_gaps(request.resume_skills, request.target_role)
        return {
            "success": True,
            "agent": "Skill Gap (RAG)",
            "target_role": request.target_role,
            "data": result
        }
    except Exception as e:
        logger.error(f"Skill gap analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Skill gap analysis failed: {str(e)}")

@app.post("/api/agents/rewrite-resume")
async def api_rewrite_resume(request: ResumeRewriteRequest):
    """Resume Rewriter Agent - Optimize resume for target role"""
    try:
        logger.info(f"Rewriting resume for: {request.target_role}")
        result = rewrite_resume(request.resume_text, request.target_role, request.missing_skills)
        return {
            "success": True,
            "agent": "Resume Rewriter",
            "target_role": request.target_role,
            "data": result
        }
    except Exception as e:
        logger.error(f"Resume rewriting error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Resume rewriting failed: {str(e)}")

@app.post("/api/agents/interview-prep")
async def api_interview_prep(request: InterviewPrepRequest):
    """Interview Prep Agent - Generate mock interview questions"""
    try:
        logger.info(f"Preparing interview for: {request.target_role}")
        result = prep_interview(request.target_role)
        return {
            "success": True,
            "agent": "Interview Prep (RAG)",
            "target_role": request.target_role,
            "data": result
        }
    except Exception as e:
        logger.error(f"Interview prep error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Interview prep failed: {str(e)}")

# ==================== Pipeline Endpoints ====================

@app.post("/api/pipeline")
async def api_pipeline(request: Request, resume_file: UploadFile = File(None), resume_text: str = Form(None), target_role: str = Form(None)):
    """Run the complete 6-agent pipeline"""
    try:
        import time
        start_time = time.time()
        body_data = {}
        content_type = request.headers.get('content-type', '')
        if 'application/json' in content_type:
            try:
                body_data = await request.json()
            except Exception:
                body_data = {}

        # Determine resume text and target role from either JSON or multipart form
        if resume_file is not None:
            content = await resume_file.read()
            filename = resume_file.filename or ''
            if resume_file.content_type == 'application/pdf' or filename.lower().endswith('.pdf'):
                try:
                    reader = PdfReader(BytesIO(content))
                    pages = [p.extract_text() or '' for p in reader.pages]
                    resume_text = '\n'.join(pages)
                except Exception:
                    resume_text = content.decode(errors='ignore')
            else:
                resume_text = content.decode('utf-8', errors='ignore')
        else:
            # prefer form field, then JSON body
            if resume_text is None or resume_text == '':
                resume_text = body_data.get('resume_text')
                if resume_text is None or resume_text == '':
                    raise HTTPException(status_code=400, detail='No resume text or file provided')

        # target_role: prefer form param, else from JSON body
        if target_role is None or target_role == '':
            target_role = body_data.get('target_role')
            if target_role is None or target_role == '':
                raise HTTPException(status_code=400, detail='target_role is required')

        logger.info(f"Starting pipeline for role: {target_role}")

        # If mock mode enabled or no GEMINI_API_KEY, return mock result
        use_mock = os.getenv('USE_MOCK', 'false').lower() in ('1', 'true', 'yes')
        gemini_key = os.getenv('GEMINI_API_KEY')
        if use_mock or not gemini_key:
            logger.info('Using MOCK pipeline response (no GEMINI_API_KEY or USE_MOCK=true)')
            result = mock_pipeline(resume_text, target_role)
        else:
            # Run real pipeline
            run_pipeline = get_run_pipeline()
            result = run_pipeline(resume_text, target_role)
        
        processing_time = time.time() - start_time
        
        return {
            "success": True,
            "resume_analysis": result.get("resume_analysis", ""),
            "job_match": result.get("job_match", ""),
            "skill_gaps": result.get("skill_gaps", ""),
            "rewritten_resume": result.get("rewritten_resume", ""),
            "interview_questions": result.get("interview_questions", ""),
            "processing_time": processing_time
        }
    except Exception as e:
        logger.error(f"Pipeline error: {str(e)}")
        msg = str(e)
        # Detect quota/rate limit messages and return 429
        if 'quota' in msg.lower() or '429' in msg:
            raise HTTPException(status_code=429, detail=f"Pipeline execution failed: {msg}")
        raise HTTPException(status_code=500, detail=f"Pipeline execution failed: {msg}")

# ==================== Root Endpoints ====================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "app": "AI Career Co-Pilot API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "health": "GET /api/health",
            "models": "GET /api/models",
            "pipeline": "POST /api/pipeline",
            "agents": {
                "analyze": "POST /api/agents/analyze-resume",
                "match": "POST /api/agents/match-job",
                "skills": "POST /api/agents/skill-gaps",
                "rewrite": "POST /api/agents/rewrite-resume",
                "interview": "POST /api/agents/interview-prep"
            },
            "admin": {
                "mock_get": "GET /api/admin/mock",
                "mock_set": "POST /api/admin/mock"
            }
        }
    }


@app.get("/api/admin/mock")
async def admin_get_mock():
    """Return whether mock mode is active"""
    use_mock = os.getenv('USE_MOCK', 'false').lower() in ('1', 'true', 'yes')
    return {"use_mock": use_mock}


@app.post("/api/admin/mock")
async def admin_set_mock(value: Dict[str, bool]):
    """Set mock mode at runtime. Body: {"use_mock": true} """
    try:
        v = value.get('use_mock', False)
        os.environ['USE_MOCK'] = 'true' if v else 'false'
        return {"use_mock": v}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/debug/run-sample")
async def debug_run_sample():
    """Run a sample pipeline using a short resume text (debug only)."""
    try:
        sample = "I am a data analyst with 5 years of experience in Python, SQL, and Tableau."
        role = "Data Analyst"
        logger.info("Running debug sample pipeline...")
        # For debug, prefer mock pipeline to avoid quota issues
        use_mock = True
        if use_mock:
            result = mock_pipeline(sample, role)
        else:
            result = run_pipeline(sample, role)
        return {"success": True, "sample_input": {"resume_text": sample, "target_role": role}, "result": result}
    except Exception as e:
        msg = str(e)
        logger.error(f"Debug sample pipeline error: {msg}")
        if 'quota' in msg.lower() or '429' in msg:
            raise HTTPException(status_code=429, detail=msg)
        raise HTTPException(status_code=500, detail=msg)

# ==================== Error Handlers ====================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global error handler"""
    logger.error(f"Unhandled error: {str(exc)}")
    return {
        "error": "Internal server error",
        "detail": str(exc)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
