
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.recommendation_service import recommend_jobs


router = APIRouter(
    prefix="/recommendations",
    tags=["Job Recommendations"]
)


@router.get("/{candidate_id}")
def get_recommendations(
    candidate_id: int,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    try:
        results = recommend_jobs(
            db=db,
            candidate_id=candidate_id,
            limit=limit
        )

        return {
            "status": "success",
            "candidate_id": candidate_id,
            "total_recommendations": len(results),
            "recommendations": results
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception as error:
        import traceback

    print("\n===== RECOMMENDATION ERROR =====")
    traceback.print_exc()
    print("================================\n")

    raise HTTPException(
        status_code=500,
        detail=f"{type(error).__name__}: {error}"
    )
