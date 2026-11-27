
from sqlalchemy.orm import Session

from app.models.job import Job
from app.services.embedding_service import embedding_service


def generate_job_text(job: Job) -> str:

    return f"""
    Job Title: {job.title}
    Company: {job.company}
    Location: {job.location}
    Description: {job.description}
    Skills: {job.skills}
    Experience Level: {job.experience_level}
    Job Type: {job.job_type}
    """


def generate_job_embeddings(db: Session):

    jobs = db.query(Job).all()

    processed = 0

    try:
        for job in jobs:

            if job.embedding is not None:
                continue

            job_text = generate_job_text(job)

            embedding = embedding_service.generate_embedding(
                job_text
            )

            job.embedding = embedding
            processed += 1

        db.commit()

        return {
            "message": "Job embeddings generated successfully",
            "processed": processed,
            "total_jobs": len(jobs)
        }

    except Exception:
        db.rollback()
        raise
