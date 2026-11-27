from pydantic import BaseModel, Field


class JobIngestionItem(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    company: str = Field(min_length=2, max_length=255)

    location: str = "Remote"

    description: str = Field(
        min_length=20
    )

    skills: str = ""

    experience_level: str = "Entry Level"

    job_type: str = "Internship"


class BulkJobIngestion(BaseModel):
    jobs: list[JobIngestionItem]