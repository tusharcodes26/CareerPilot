from langchain_core.tools import tool

from app.core.database import SessionLocal
from app.models.candidate import Candidate
from app.services.search_service import semantic_job_search
from app.services.recommendation_service import recommend_jobs


@tool
def search_jobs(query: str) -> dict:
    """
    Search available jobs using semantic similarity.

    Use this when the user asks to find or search for jobs
    based on skills, technologies, roles, or natural-language
    requirements.
    """

    db = SessionLocal()

    try:
        results = semantic_job_search(
            db=db,
            search_query=query,
            limit=5
        )

        return {
            "query": query,
            "results": results
        }

    finally:
        db.close()


@tool
def get_job_recommendations(candidate_id: int) -> dict:
    """
    Get personalized job recommendations for a candidate.

    Use this when the user asks which jobs are best suited
    for them or asks for personalized recommendations.
    """

    db = SessionLocal()

    try:
        results = recommend_jobs(
            db=db,
            candidate_id=candidate_id,
            limit=5
        )

        return {
            "candidate_id": candidate_id,
            "recommendations": results
        }

    finally:
        db.close()


@tool
def get_candidate_profile(candidate_id: int) -> dict:
    """
    Retrieve a candidate's stored profile.

    Use this when information about the candidate's skills,
    experience, preferred role, location, or resume profile
    is needed.
    """

    db = SessionLocal()

    try:
        candidate = (
            db.query(Candidate)
            .filter(Candidate.id == candidate_id)
            .first()
        )

        if not candidate:
            return {
                "error": "Candidate not found"
            }

        return {
            "candidate_id": candidate.id,
            "name": candidate.name,
            "skills": candidate.skills,
            "experience": candidate.experience,
            "preferred_role": candidate.preferred_role,
            "preferred_location": candidate.preferred_location,
            "resume_profile": candidate.resume_profile
        }

    finally:
        db.close()


career_tools = [
    search_jobs,
    get_job_recommendations,
    get_candidate_profile
]