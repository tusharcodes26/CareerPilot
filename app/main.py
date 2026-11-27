from fastapi import FastAPI

from app.core.database import Base, engine
from app.models.job import Job
from app.models.candidate import Candidate
from app.api.routes.jobs import router as jobs_router
from app.api.routes.candidates import router as candidates_router
from app.api.routes.resumes import router as resumes_router
from app.api.routes.embeddings import router as embeddings_router
from app.api.routes.search import router as search_router
from app.api.routes.recommendations import router as recommendations_router
from app.api.routes.ingestion import router as ingestion_router
from app.api.routes.health import router as health_router
from app.api.routes.agent import router as agent_router
from fastapi.middleware.cors import CORSMiddleware


# Create database tables
Base.metadata.create_all(bind=engine)


# Initialize FastAPI
app = FastAPI(
    title="CareerPilot AI",
    description="AI-powered career recommendation platform",
    version="1.0.0"   
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register routes
app.include_router(health_router)
app.include_router(jobs_router)
app.include_router(candidates_router)
app.include_router(resumes_router)
app.include_router(embeddings_router)
app.include_router(search_router)
app.include_router(recommendations_router)
app.include_router(ingestion_router)
app.include_router(agent_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to CareerPilot AI",
        "status": "running"
    }