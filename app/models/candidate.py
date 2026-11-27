
from sqlalchemy import String, Integer, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    skills: Mapped[str] = mapped_column(
        Text,
        default=""
    )

    experience: Mapped[str] = mapped_column(
        Text,
        default=""
    )

    preferred_role: Mapped[str] = mapped_column(
        String(255),
        default=""
    )

    preferred_location: Mapped[str] = mapped_column(
        String(255),
        default="Remote"
    )

    resume_profile: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )
