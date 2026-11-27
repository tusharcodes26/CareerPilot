
from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException
)

from app.services.resume_parser import extract_resume_text
from app.services.gemini_service import analyze_resume

from sqlalchemy.orm import Session
from fastapi import Depends

from app.core.database import get_db
from app.models.candidate import Candidate


router = APIRouter(
    prefix="/resumes",
    tags=["Resume Intelligence"]
)


# Maximum resume size: 5 MB
MAX_FILE_SIZE = 5 * 1024 * 1024


async def process_pdf(file: UploadFile) -> bytes:
    """Validate and read an uploaded PDF."""

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must be under 5 MB"
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    return content


# ==========================================
# 1. PARSE RESUME - Extract raw PDF text
# ==========================================

@router.post("/parse")
async def parse_resume(
    file: UploadFile = File(...)
):
    try:
        content = await process_pdf(file)

        extracted_text = extract_resume_text(content)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found in PDF"
            )

        return {
            "filename": file.filename,
            "status": "success",
            "extracted_text": extracted_text
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Resume parsing failed"
        )

    finally:
        await file.close()


# ==========================================
# 2. ANALYZE RESUME - Gemini AI intelligence
# ==========================================

@router.post("/analyze")
async def analyze_uploaded_resume(
    file: UploadFile = File(...)
):
    try:
        content = await process_pdf(file)

        # Extract text from PDF
        extracted_text = extract_resume_text(content)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found in PDF"
            )

        # Analyze resume using Gemini
        profile = analyze_resume(extracted_text)

        return {
            "filename": file.filename,
            "status": "success",
            "message": "Resume analyzed successfully",
            "profile": profile.model_dump()
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI resume analysis failed. Check Gemini configuration and try again."
        )

    finally:
        await file.close()

    
# ==========================================
# 3. ANALYZE AND SAVE RESUME TO DATABASE
# ==========================================

@router.post("/analyze/{candidate_id}")
async def analyze_and_save_resume(
    candidate_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        # Find candidate
        candidate = db.query(Candidate).filter(
            Candidate.id == candidate_id
        ).first()

        if not candidate:
            raise HTTPException(
                status_code=404,
                detail="Candidate not found"
            )

        # Validate and read PDF
        content = await process_pdf(file)

        # Extract resume text
        extracted_text = extract_resume_text(content)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found in PDF"
            )

        # Analyze using Gemini
        profile = analyze_resume(extracted_text)

        # Convert Pydantic model into dictionary
        profile_data = profile.model_dump()

        # Save structured profile
        candidate.resume_profile = profile_data

        # Update skills
        candidate.skills = ", ".join(
            profile.skills
        )

        # Update experience summary
        experience_details = []

        for item in profile.experience:
            experience_details.append(
                f"{item.role} at {item.company} ({item.duration}): "
                f"{item.description}"
            )

        candidate.experience = "\n".join(
            experience_details
        )

        # Update name only if extracted
        if profile.name.strip():
            candidate.name = profile.name

        db.commit()
        db.refresh(candidate)

        return {
            "status": "success",
            "message": "Resume analyzed and saved successfully",
            "candidate_id": candidate.id,
            "candidate_name": candidate.name,
            "skills": candidate.skills,
            "resume_profile": candidate.resume_profile
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=502,
            detail="Resume analysis or database save failed"
        )

    finally:
        await file.close()

