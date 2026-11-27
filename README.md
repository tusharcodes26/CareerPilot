# CareerPilot AI

**Full-stack AI career intelligence, semantic job discovery, hybrid recommendation, and conversational copilot platform** built with **React**, **FastAPI**, **Google Gemini**, **LangGraph**, **SentenceTransformers**, and **PostgreSQL + pgvector**.

CareerPilot AI turns unstructured PDF resumes into validated candidate profiles, retrieves semantically relevant opportunities with 384-dimensional vector search, ranks matches using an explainable multi-signal hybrid scoring engine, and powers a tool-calling LangGraph career assistant.

---

## Table of Contents

- [System Architecture](#system-architecture)
- [Core Capabilities](#core-capabilities)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start & Setup](#quick-start--setup)
- [API Overview](#api-overview)
- [Evaluation Metrics](#evaluation-metrics)
- [Technical Decisions & Trade-offs](#technical-decisions--trade-offs)
- [UI Walkthrough & Screenshots](#ui-walkthrough--screenshots)

---

## System Architecture

![CareerPilot AI System Architecture](docs/architecture.svg)

### End-to-End Request & Data Flow

```mermaid
flowchart LR
    UI["React 19 + Vite UI<br/>(Dashboard, Discover, Resume, Copilot)"]
    API["FastAPI + Pydantic v2<br/>(9 Route Modules, CORS)"]
    LG["LangGraph ReAct Agent<br/>(InMemorySaver + 3 Tools)"]
    GEM["Google Gemini<br/>(Chat + Structured JSON Extraction)"]
    EMB["all-MiniLM-L6-v2<br/>(384-d L2-Normalized Vectors)"]
    REC["Hybrid Recommender<br/>(Semantic + Skills + Role + Location)"]
    DB[("PostgreSQL 18 + pgvector<br/>jobs & candidates")]

    UI -->|Axios REST & Multipart PDF| API
    API -->|/agent/chat| LG
    API -->|/resumes/analyze| GEM
    API -->|/search/jobs & /ingestion/jobs| EMB
    API -->|/recommendations| REC
    LG -->|LLM reasoning| GEM
    LG -->|search_jobs, recommendations, profile| REC
    LG -->|candidate lookup| DB
    EMB -->|cosine_distance| DB
    REC -->|Top-50 pgvector recall + re-rank| DB
    GEM -->|ResumeProfile JSON| DB
```

---

## Core Capabilities

1. **Resume Intelligence (`POST /resumes/analyze/{candidate_id}`)**:
   - Validates PDF uploads (`<= 5 MB`, `%PDF-` header check) and extracts raw text via `pypdf`.
   - Uses Google Gemini (`google-genai`) with `response_schema=ResumeProfile` (`temperature=0.1`) to extract grounded skills, education, experience, projects, recommended roles, and a professional summary into PostgreSQL JSON storage.
2. **Semantic Job Discovery (`GET /search/jobs`)**:
   - Encodes natural-language queries with `sentence-transformers/all-MiniLM-L6-v2` into L2-normalized 384-dimensional vectors.
   - Queries `pgvector` using cosine distance (`Job.embedding.cosine_distance`) and returns ranked similarity percentages.
3. **Explainable Hybrid Recommender (`GET /recommendations/{candidate_id}`)**:
   - Builds a composite candidate profile text (`skills`, `experience`, `preferred_role`, `professional_summary`), retrieves the top-50 vector matches from `pgvector`, and re-ranks them using four weighted signals:
     $$\text{Final Score} = 0.45 \cdot \text{Semantic} + 0.30 \cdot \text{Skill Overlap} + 0.15 \cdot \text{Role Alignment} + 0.10 \cdot \text{Location}$$
   - Normalizes common skill aliases (e.g., `postgres`/`postgresql`, `reactjs`/`react.js`, `ml`/`machine learning`) and generates transparent `matched_skills`, `missing_skills`, and natural-language explanations.
4. **LangGraph Career Copilot (`POST /agent/chat`)**:
   - Stateful ReAct agent (`create_react_agent` + `InMemorySaver` checkpointer keyed by `session_id`) backed by `ChatGoogleGenerativeAI`.
   - Grounded by three live database tools (`search_jobs`, `get_job_recommendations`, `get_candidate_profile`) so responses cite actual stored roles, scores, and skill gaps rather than hallucinating openings.
5. **Bulk Job Ingestion & Embedding Pipeline (`POST /ingestion/jobs`, `POST /embeddings/generate-jobs`)**:
   - Performs case-insensitive deduplication on `(title, company, location)` and generates embeddings at ingestion time or via backfill.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 19, Vite 8, Axios, Lucide React, React Markdown, Nginx 1.27 |
| **Backend API** | FastAPI, Uvicorn, Pydantic v2, Pydantic Settings, `pypdf` |
| **AI & Agents** | LangGraph (`create_react_agent`), LangChain Google GenAI, `google-genai` |
| **Embeddings & ML** | SentenceTransformers (`all-MiniLM-L6-v2`), PyTorch, Scikit-learn, NumPy |
| **Database** | PostgreSQL 18, `pgvector` (`Vector(384)`), SQLAlchemy 2.x, Psycopg 3 |
| **Infrastructure** | Docker, Docker Compose (multi-container: `db`, `api`, `web`) |

---

## Project Structure

```text
CareerPilotAI/
├── app/
│   ├── agents/
│   │   ├── career_agent.py          # LangGraph ReAct agent + InMemorySaver
│   │   └── tools.py                 # search_jobs, get_job_recommendations, get_candidate_profile
│   ├── api/routes/                  # FastAPI routers (health, jobs, candidates, resumes, search, recommendations, ingestion, embeddings, agent)
│   ├── core/
│   │   ├── config.py                # Pydantic settings (.env)
│   │   └── database.py              # SQLAlchemy engine & session dependency
│   ├── models/                      # Job (Vector(384)) & Candidate (JSON resume_profile)
│   ├── schemas/                     # Request/response & ResumeProfile schemas
│   ├── services/                    # Embedding, Gemini extraction, ingestion, semantic search & hybrid recommender
│   └── main.py                      # FastAPI entrypoint & CORS middleware
├── frontend/
│   ├── src/
│   │   ├── api/                     # Axios client & API wrappers
│   │   ├── components/              # Sidebar, JobCard, MatchScore ring
│   │   └── pages/                   # Dashboard, DiscoverJobs, ResumeIntelligence, CareerCopilot
│   ├── Dockerfile                   # Multi-stage Node 22 build -> Nginx 1.27
│   └── nginx.conf
├── tests/evaluation/
│   ├── evaluate_search.py           # Precision@K, Recall@K, Hit Rate@K, MRR harness
│   └── search_cases.json            # Ground-truth natural-language query test cases
├── docs/
│   ├── architecture.svg             # System architecture diagram
│   └── screenshots/                 # UI screenshot assets
├── docker-compose.yml               # Orchestrates pgvector DB, FastAPI API, Nginx web
├── Dockerfile                       # Python 3.12 backend container
├── requirements.txt
└── .env.example
```

---

## Quick Start & Setup

### Prerequisites

- **Docker & Docker Compose** (recommended), or Python 3.12+ and Node.js 22+
- A **Google Gemini API key**

### 1. Configure Environment Variables

```bash
cp .env.example .env
```

Update `.env` with your `GEMINI_API_KEY` (and adjust `DATABASE_URL` if not using the Compose defaults).

### 2. Run with Docker Compose (Recommended)

```bash
docker compose up --build
```

Services exposed:
- **Frontend (Nginx)**: `http://localhost:3000`
- **Backend API (FastAPI)**: `http://localhost:8000`
- **Interactive Swagger Docs**: `http://localhost:8000/docs`
- **PostgreSQL + pgvector**: `localhost:5433` (user `postgres`, db `careerpilot`)

> **Note**: Make sure the `vector` extension is enabled in PostgreSQL (`CREATE EXTENSION IF NOT EXISTS vector;`) before creating tables if initializing a fresh database outside a pre-configured image.

### 3. Run Locally Without Docker

**Backend:**
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```
The Vite dev server runs at `http://localhost:5173` and connects to `VITE_API_URL` (default `http://127.0.0.1:8000`).

### 4. Seed Jobs & Candidate Data

1. Create a candidate via `POST /candidates/` (the default frontend dashboard targets `candidate_id = 1`).
2. Ingest jobs via `POST /ingestion/jobs` (automatically generates 384-d embeddings), or generate embeddings for existing rows via `POST /embeddings/generate-jobs`.
3. Optionally verify connectivity with `python test_db.py` and `python test_gemini.py`.

---

## API Overview

Interactive OpenAPI documentation is served at `/docs` and `/redoc`.

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/health` | Service health and version check |
| `POST` | `/jobs/` | Create a single job listing |
| `GET` | `/jobs/` | List all jobs (newest first) |
| `GET` / `DELETE` | `/jobs/{job_id}` | Retrieve or delete a job by ID |
| `POST` | `/ingestion/jobs` | Bulk-ingest jobs with duplicate detection and embedding generation |
| `POST` | `/embeddings/generate-jobs` | Backfill embeddings for jobs missing vectors |
| `POST` | `/candidates/` | Register a candidate profile (unique email) |
| `GET` | `/candidates/` / `/candidates/{id}` | List candidates or fetch a single candidate |
| `POST` | `/resumes/parse` | Extract raw text from an uploaded PDF (`<= 5 MB`) |
| `POST` | `/resumes/analyze` | Extract structured `ResumeProfile` JSON via Gemini |
| `POST` | `/resumes/analyze/{candidate_id}` | Analyze PDF and persist skills, experience & JSON profile to candidate |
| `GET` | `/search/jobs?q=...&limit=10` | Natural-language semantic vector search via `pgvector` |
| `GET` | `/recommendations/{candidate_id}?limit=10` | Hybrid multi-signal ranked job recommendations with explanations |
| `POST` | `/agent/chat` | Conversational Career Copilot (`message`, `session_id`, `candidate_id`) |

---

## Evaluation Metrics

Semantic retrieval quality is measured using the offline IR evaluation harness in [`tests/evaluation/evaluate_search.py`](tests/evaluation/evaluate_search.py) against curated ground-truth relevance judgments in [`tests/evaluation/search_cases.json`](tests/evaluation/search_cases.json) (`TOP_K = 3` across 5 representative natural-language queries).

### Run Evaluation

```bash
python -m tests.evaluation.evaluate_search
```

### Measured Results (`TOP_K = 3`)

| Metric | Score | Definition & Notes |
| :--- | :---: | :--- |
| **Mean Precision@3** | **0.467** | Average fraction of top-3 results marked relevant (`0.67` on 2-relevant-ID queries, `0.33` on 1-relevant-ID queries — the theoretical upper bound for this benchmark) |
| **Mean Recall@3** | **1.000** | 100% of ground-truth relevant jobs retrieved within the top 3 results |
| **Hit Rate@3** | **1.000** | Every query returned at least one relevant job in the top 3 |
| **MRR (Mean Reciprocal Rank)** | **1.000** | First relevant job ranked **#1** across all 5 benchmark queries |

<details>
<summary>Per-query breakdown from live evaluation run</summary>

| Query | Expected IDs | Retrieved Top-3 | P@3 | R@3 | Hit@3 | RR |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `Remote AI internship using Python, LLMs and RAG` | `[1, 3]` | `[1, 3, 6]` | 0.67 | 1.00 | 1.00 | 1.00 |
| `Java Spring Boot backend internship with PostgreSQL` | `[5]` | `[5, 4, 7]` | 0.33 | 1.00 | 1.00 | 1.00 |
| `Remote full stack internship using React and Node.js` | `[7]` | `[7, 5, 4]` | 0.33 | 1.00 | 1.00 | 1.00 |
| `Machine learning internship using Python and data processing` | `[6]` | `[6, 1, 3]` | 0.33 | 1.00 | 1.00 | 1.00 |
| `Backend software engineering internship using APIs, SQL and Docker` | `[4, 5]` | `[4, 5, 1]` | 0.67 | 1.00 | 1.00 | 1.00 |

</details>

---

## Technical Decisions & Trade-offs

1. **PostgreSQL + `pgvector` over a Separate Vector Database**
   - Keeps relational candidate/job metadata (`JSON` resume profiles, unique emails, skill lists) and `Vector(384)` embeddings in a single ACID store, avoiding dual-write synchronization complexity and extra infrastructure.
2. **Local `all-MiniLM-L6-v2` Embeddings vs. Hosted Embedding APIs**
   - Eliminates per-query embedding latency and API cost during bulk job ingestion, vector search, and role-similarity scoring, while producing compact 384-d normalized vectors (`normalize_embeddings=True`) where dot product equals cosine similarity.
3. **Two-Stage Retrieval + Hybrid Re-Ranking (`Top-50` -> Weighted Score)**
   - Pure vector similarity misses hard constraints like explicit skill overlap and location preferences. Retrieving the top-50 semantic candidates via `pgvector` and re-ranking with `0.45` semantic + `0.30` aliased skill overlap + `0.15` role alignment + `0.10` location match yields deterministic, explainable match scores and concrete skill-gap feedback.
4. **Structured LLM Outputs (`ResumeProfile` Pydantic Schema) at Low Temperature (`0.1`)**
   - Enforces type-safe JSON extraction via Gemini's native `response_schema` with explicit anti-hallucination prompting, ensuring downstream recommendation and UI components always receive valid fields.
5. **LangGraph ReAct Agent with `InMemorySaver` Checkpointing**
   - Gives Career Copilot multi-turn memory per `session_id` and binds database-backed tools (`search_jobs`, `get_job_recommendations`, `get_candidate_profile`) so answers stay grounded in live database state. *Trade-off:* `InMemorySaver` is fast for single-instance/demo deployments; scaling horizontally across multiple API workers would swap in a PostgreSQL-backed LangGraph checkpointer.

---

## UI Walkthrough & Screenshots

### 1. Personalized Career Dashboard
Candidate career snapshot, detected resume skills, AI skill-gap insight, and top hybrid-ranked job matches (`semantic + skills + role + location`).

![CareerPilot AI Dashboard](docs/screenshots/dashboard.png)

### 2. Vector-Powered Semantic Job Discovery
Natural-language search embedded via `all-MiniLM-L6-v2` and ranked with `pgvector` cosine similarity.

![CareerPilot AI Discover Jobs](docs/screenshots/discover-jobs.png)

### 3. Gemini Resume Intelligence
Drag-and-drop PDF upload (`pypdf` + `google-genai` structured `ResumeProfile` output) that populates skills, experience, education, and recommended roles.

![CareerPilot AI Resume Intelligence](docs/screenshots/resume-intelligence.png)

### 4. LangGraph + Gemini Career Copilot
Multi-turn conversational assistant backed by `create_react_agent`, `InMemorySaver`, and live database tools.

![CareerPilot AI Career Copilot](docs/screenshots/career-copilot.png)
