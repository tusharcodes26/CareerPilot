
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.search_service import semantic_job_search


router = APIRouter(
    prefix="/search",
    tags=["Semantic Search"]
)


@router.get("/jobs")
def search_jobs(
    q: str = Query(
        ...,
        min_length=3,
        description="Natural language job search query"
    ),
    limit: int = Query(
        10,
        ge=1,
        le=50
    ),
    db: Session = Depends(get_db)
):
    try:
        results = semantic_job_search(
            db=db,
            search_query=q,
            limit=limit
        )

        return {
            "status": "success",
            "query": q,
            "total_results": len(results),
            "results": results
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Semantic job search failed"
        )
