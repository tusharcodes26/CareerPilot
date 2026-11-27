from pydantic import BaseModel, ConfigDict, EmailStr


class CandidateCreate(BaseModel):
    name: str
    email: EmailStr
    skills: str = ""
    experience: str = ""
    preferred_role: str = ""
    preferred_location: str = "Remote"


class CandidateResponse(CandidateCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)