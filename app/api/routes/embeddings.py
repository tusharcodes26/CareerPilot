
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.job_embedding_service import generate_job_embeddings

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/embeddings",
    tags=["Semantic Search"]
)


@router.post("/generate-jobs")
def generate_embeddings(
    db: Session = Depends(get_db)
):
    try:
        return generate_job_embeddings(db)

    except Exception as error:
        db.rollback()

        logger.exception("Job embedding generation failed")

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
