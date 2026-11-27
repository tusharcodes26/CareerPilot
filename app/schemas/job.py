from pydantic import BaseModel, ConfigDict


class JobCreate(BaseModel):
    title: str
    company: str
    location: str = "Remote"
    description: str
    skills: str = ""
    experience_level: str = "Entry Level"
    job_type: str = "Internship"


class JobResponse(JobCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)