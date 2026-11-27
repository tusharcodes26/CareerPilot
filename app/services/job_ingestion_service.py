from sqlalchemy.orm import Session

from app.models.job import Job
from app.services.embedding_service import embedding_service


def ingest_jobs(db: Session, jobs_data: list[dict]) -> dict:
    created = 0
    duplicates = 0
    failed = 0

    for data in jobs_data:
        try:
            title = data["title"].strip()
            company = data["company"].strip()
            location = data.get("location", "Remote").strip()

            # Simple duplicate detection
            existing_job = (
                db.query(Job)
                .filter(
                    Job.title.ilike(title),
                    Job.company.ilike(company),
                    Job.location.ilike(location)
                )
                .first()
            )

            if existing_job:
                duplicates += 1
                continue

            description = data["description"].strip()
            skills = data.get("skills", "").strip()

            embedding_text = f"""
            Job Title: {title}
            Company: {company}
            Location: {location}
            Description: {description}
            Skills: {skills}
            Experience Level: {data.get("experience_level", "Entry Level")}
            Job Type: {data.get("job_type", "Internship")}
            """

            embedding = embedding_service.generate_embedding(
                embedding_text
            )

            job = Job(
                title=title,
                company=company,
                location=location,
                description=description,
                skills=skills,
                experience_level=data.get(
                    "experience_level",
                    "Entry Level"
                ),
                job_type=data.get(
                    "job_type",
                    "Internship"
                ),
                embedding=embedding
            )

            db.add(job)
            db.commit()

            created += 1

        except Exception:
            db.rollback()
            failed += 1

    return {
        "created": created,
        "duplicates_skipped": duplicates,
        "failed": failed,
        "total_received": len(jobs_data)
    }