# 🚀 AI Career Co-Pilot

A 6-agent AI system (with RAG) that helps a job seeker go from resume to interview-ready.

**Tech Stack:**

- 🤖 **Backend:** FastAPI + Python (6 AI Agents)
- ⚛️ **Frontend:** React + TypeScript
- 🧠 **LLM:** Google Gemini API
- 🔍 **RAG:** ChromaDB + Sentence Transformers
- 🐳 **Deployment:** Docker + Docker Compose

## 🤖 The 6 Agents

1. **Resume Analyzer Agent** — Extracts skills/experience from resume text
2. **Job Matcher Agent** — Scores fit against the target role
3. **Skill Gap Agent (RAG)** — Retrieves required skills from knowledge base, finds gaps
4. **Resume Rewriter Agent** — Rewrites the resume for the target role
5. **Interview Prep Agent (RAG)** — Retrieves interview questions, builds a mock interview
6. **Orchestrator Agent** — Runs agents 1–5 in sequence, passing data between them

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# 1. Setup environment
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# 2. Start all services
docker-compose up -d

# 3. Access the app
# Frontend:  http://localhost:3000
# Backend:   http://localhost:8000
# API Docs:  http://localhost:8000/docs
```

### Option 2: Local Development

**Backend:**

```bash
pip install -r requirements.txt
python backend/main.py
# Runs on http://localhost:8000
```

**Frontend (new terminal):**

```bash
cd frontend
npm install
npm start
# Runs on http://localhost:3000
```

### Option 3: Streamlit (Legacy)

```bash
pip install -r requirements.txt
python rag/build_skill_db.py
python rag/build_interview_db.py
streamlit run app.py
```

## 🔑 Setup Environment

1. **Get Gemini API Key**
   - Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Create/copy API key
   - Add to `.env` file: `GEMINI_API_KEY=your_key_here`

2. **Build RAG Databases** (one-time only)
   ```bash
   python rag/build_skill_db.py
   python rag/build_interview_db.py
   ```

## 📡 API Endpoints

Base URL: `http://localhost:8000`

| Method | Endpoint                     | Description                   |
| ------ | ---------------------------- | ----------------------------- |
| GET    | `/api/health`                | Health check                  |
| GET    | `/api/models`                | Available Gemini models       |
| POST   | `/api/pipeline`              | Run complete 6-agent pipeline |
| POST   | `/api/agents/analyze-resume` | Resume Analyzer               |
| POST   | `/api/agents/match-job`      | Job Matcher                   |
| POST   | `/api/agents/skill-gaps`     | Skill Gap Finder              |
| POST   | `/api/agents/rewrite-resume` | Resume Rewriter               |
| POST   | `/api/agents/interview-prep` | Interview Prep                |

**Interactive API Documentation:** http://localhost:8000/docs

## 📁 Project Structure

```
career-copilot/
├── backend/
│   └── main.py               # FastAPI server with REST endpoints
├── frontend/
│   ├── src/
│   │   ├── App.js           # Main React component
│   │   ├── components/      # React components
│   │   │   ├── ResumeForm.js
│   │   │   ├── Results.js
│   │   │   └── LoadingSpinner.js
│   │   └── App.css, index.css
│   ├── package.json
│   └── public/index.html
├── agents/
│   ├── resume_analyzer.py   # Agent 1
│   ├── job_matcher.py       # Agent 2
│   ├── skill_gap.py         # Agent 3 (RAG)
│   ├── resume_rewriter.py   # Agent 4
│   ├── interview_prep.py    # Agent 5 (RAG)
│   └── orchestrator.py      # Agent 6
├── rag/
│   ├── vector_store.py
│   ├── build_skill_db.py
│   └── build_interview_db.py
├── data/
│   ├── skills_knowledge.json
│   └── interview_questions.json
├── docker-compose.yml        # Docker setup
├── Dockerfile.backend
├── Dockerfile.frontend
├── nginx.conf               # Reverse proxy config
├── requirements.txt
├── .env.example
└── DEPLOYMENT.md            # Deployment guides
```

## 🚢 Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for complete guides:

- 🐳 **Docker Compose** — Local/development
- ☁️ **Heroku** — Quick cloud deployment
- 🚂 **Railway** — Modern hosting
- 📦 **Render** — Full-stack hosting
- 🔧 **AWS EC2** — Self-managed server
- ⚙️ **Kubernetes** — Enterprise scale

**Quick example:**

```bash
docker-compose up -d
# App ready at http://localhost:3000
```

## ⚠️ Important Notes

- **API Quota:** Free tier limited to 5 requests/minute. Upgrade for unlimited usage.
- **Environment Variables:** Never commit `.env` — add to `.gitignore`
- **RAG Update:** To add job roles, update JSON files in `data/` and rebuild databases
- **CORS:** Currently allows all origins. Configure for production.

## 🛠️ Development

### Frontend Development

```bash
cd frontend
npm install
npm start        # Development server
npm run build    # Production build
npm test        # Run tests
```

### Backend Development

```bash
pip install -r requirements.txt
python backend/main.py

# For development with auto-reload:
pip install uvicorn
uvicorn backend.main:app --reload
```

### Building Docker Images

```bash
# Backend
docker build -f Dockerfile.backend -t career-copilot-api .

# Frontend
docker build -f Dockerfile.frontend -t career-copilot-ui .
```

## 📊 System Architecture

```
User Browser
    ↓
React Frontend (3000)
    ↓
Nginx Reverse Proxy
    ↓
FastAPI Backend (8000)
    ├── Resume Analyzer Agent
    ├── Job Matcher Agent
    ├── Skill Gap Agent (with RAG)
    ├── Resume Rewriter Agent
    ├── Interview Prep Agent (with RAG)
    └── Orchestrator
         ↓
    Google Gemini API
    (6 sequential AI calls)
         ↓
    ChromaDB (Vector Database)
    (RAG knowledge bases)
```

## 🔒 Security

- Use environment variables for sensitive data
- Enable HTTPS in production
- Implement API rate limiting
- Use strong CORS policies
- Regular dependency updates
- Monitor logs for anomalies

## 📈 Performance

- Gzip compression enabled
- Nginx caching configured
- Static asset optimization
- API response optimization
- Optional Redis caching for RAG results

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📝 License

This project is open source and available under the MIT License.

## 🆘 Support

- **Issues:** GitHub Issues
- **Docs:** See [DEPLOYMENT.md](DEPLOYMENT.md) for deployment help
- **API Docs:** http://localhost:8000/docs

---

**Made with ❤️ using AI agents and React** | Last Updated: 2026-07-04
