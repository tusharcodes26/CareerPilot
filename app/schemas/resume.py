from pydantic import BaseModel, Field


class Education(BaseModel):
    degree: str = ""
    institution: str = ""
    graduation_year: str = ""


class Experience(BaseModel):
    role: str = ""
    company: str = ""
    duration: str = ""
    description: str = ""


class Project(BaseModel):
    name: str = ""
    technologies: list[str] = Field(default_factory=list)
    description: str = ""


class ResumeProfile(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""

    skills: list[str] = Field(default_factory=list)

    education: list[Education] = Field(
        default_factory=list
    )

    experience: list[Experience] = Field(
        default_factory=list
    )

    projects: list[Project] = Field(
        default_factory=list
    )

    recommended_roles: list[str] = Field(
        default_factory=list
    )

    professional_summary: str = ""