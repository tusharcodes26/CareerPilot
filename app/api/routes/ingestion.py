from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.ingestion import BulkJobIngestion
from app.services.job_ingestion_service import ingest_jobs


router = APIRouter(
    prefix="/ingestion",
    tags=["Job Ingestion"]
)


@router.post("/jobs")
def bulk_ingest_jobs(
    payload: BulkJobIngestion,
    db: Session = Depends(get_db)
):
    try:
        jobs_data = [
            job.model_dump()
            for job in payload.jobs
        ]

        result = ingest_jobs(
            db=db,
            jobs_data=jobs_data
        )

        return {
            "status": "success",
            **result
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Job ingestion failed"
        )