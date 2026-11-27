
from sqlalchemy.orm import Session

from app.models.job import Job
from app.services.embedding_service import embedding_service


def semantic_job_search(
    db: Session,
    search_query: str,
    limit: int = 10
):
    if not search_query.strip():
        raise ValueError("Search query cannot be empty")

    # Convert user query into a 384-dimensional vector
    query_embedding = embedding_service.generate_embedding(
        search_query
    )

    # Calculate cosine distance using pgvector
    distance = Job.embedding.cosine_distance(
        query_embedding
    )

    # Retrieve jobs ordered by semantic relevance
    results = (
        db.query(Job, distance.label("distance"))
        .filter(Job.embedding.is_not(None))
        .order_by(distance.asc())
        .limit(limit)
        .all()
    )

    jobs = []

    for job, distance_score in results:

        similarity = max(
            0.0,
            min(1.0, 1.0 - float(distance_score))
        )

        jobs.append({
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "description": job.description,
            "skills": job.skills,
            "experience_level": job.experience_level,
            "job_type": job.job_type,
            "similarity_score": round(similarity * 100, 2)
        })

    return jobs
