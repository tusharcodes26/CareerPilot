from sqlalchemy import String, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column

from pgvector.sqlalchemy import Vector


from app.core.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    title: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    company: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    location: Mapped[str] = mapped_column(
        String(255), default="Remote"
    )

    description: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    skills: Mapped[str] = mapped_column(
        Text, default=""
    )

    experience_level: Mapped[str] = mapped_column(
        String(100), default="Entry Level"
    )

    job_type: Mapped[str] = mapped_column(
        String(100), default="Internship"
    )

    embedding: Mapped[list[float] | None] = mapped_column(
    Vector(384),
    nullable=True
    )

    
