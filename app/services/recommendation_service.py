from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.candidate import Candidate
from app.services.embedding_service import embedding_service


# ---------------------------------------------------------
# Skill normalization
# ---------------------------------------------------------

SKILL_ALIASES = {
    "postgres": "postgresql",
    "postgresql": "postgresql",

    "react": "react.js",
    "reactjs": "react.js",
    "react.js": "react.js",

    "node": "node.js",
    "nodejs": "node.js",
    "node.js": "node.js",

    "rest api": "rest APIs",
    "rest apis": "rest APIs",
    "restful api": "rest APIs",
    "restful apis": "rest APIs",
    "restful architecture": "rest APIs",

    "spring": "spring boot",
    "springboot": "spring boot",
    "spring boot": "spring boot",

    "ml": "machine learning",
    "machine learning": "machine learning",

    "js": "javascript",
    "javascript": "javascript",
}


def normalize_skill(skill: str) -> str:
    skill = skill.strip().lower()

    return SKILL_ALIASES.get(
        skill,
        skill
    )


def parse_skills(skills_string: str) -> set[str]:
    if not skills_string:
        return set()

    return {
        normalize_skill(skill)
        for skill in skills_string.split(",")
        if skill.strip()
    }


# ---------------------------------------------------------
# Role relevance
# ---------------------------------------------------------

def calculate_role_score(
    preferred_role: str,
    job: Job
) -> float:

    if not preferred_role:
        return 0.5

    preferred_embedding = (
        embedding_service.generate_embedding(
            preferred_role
        )
    )

    job_role_text = (
        f"{job.title}. "
        f"{job.description}"
    )

    job_embedding = (
        embedding_service.generate_embedding(
            job_role_text
        )
    )

    # Both embeddings are normalized.
    # Dot product therefore behaves like cosine similarity.
    similarity = sum(
        a * b
        for a, b in zip(
            preferred_embedding,
            job_embedding
        )
    )

    # Keep score within expected range.
    return max(
        0.0,
        min(1.0, similarity)
    )


# ---------------------------------------------------------
# Recommendation explanation
# ---------------------------------------------------------

def build_explanation(
    job: Job,
    matched_skills: list[str],
    missing_skills: list[str],
    semantic_score: float,
    role_score: float
) -> str:

    reasons = []

    if matched_skills:
        reasons.append(
            "Your profile matches skills such as "
            + ", ".join(matched_skills[:5])
            + "."
        )

    if semantic_score >= 0.60:
        reasons.append(
            "Your overall experience is semantically "
            "similar to this role."
        )

    if role_score >= 0.60:
        reasons.append(
            "This position aligns with your preferred "
            "career direction."
        )

    if missing_skills:
        reasons.append(
            "Skills worth strengthening include "
            + ", ".join(missing_skills[:3])
            + "."
        )

    if not reasons:
        reasons.append(
            "This role has some relevance to your "
            "current candidate profile."
        )

    return " ".join(reasons)


# ---------------------------------------------------------
# Main recommendation engine
# ---------------------------------------------------------

def recommend_jobs(
    db: Session,
    candidate_id: int,
    limit: int = 10
):

    # 1. Fetch candidate
    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == candidate_id
        )
        .first()
    )

    if not candidate:
        raise ValueError(
            "Candidate not found"
        )

    profile = candidate.resume_profile or {}

    # 2. Construct candidate representation
    candidate_text = f"""
    Skills:
    {candidate.skills}

    Experience:
    {candidate.experience}

    Preferred Role:
    {candidate.preferred_role}

    Professional Summary:
    {profile.get("professional_summary", "")}
    """

    # 3. Candidate embedding
    candidate_embedding = (
        embedding_service.generate_embedding(
            candidate_text
        )
    )

    # 4. Vector retrieval
    distance = (
        Job.embedding.cosine_distance(
            candidate_embedding
        )
    )

    results = (
        db.query(
            Job,
            distance.label("distance")
        )
        .filter(
            Job.embedding.is_not(None)
        )
        .order_by(
            distance.asc()
        )
        .limit(50)
        .all()
    )

    candidate_skills = parse_skills(
        candidate.skills
    )

    recommendations = []

    # 5. Rank retrieved jobs
    for job, distance_score in results:

        # -------------------------
        # Semantic score
        # -------------------------

        semantic_score = max(
            0.0,
            min(
                1.0,
                1.0 - float(distance_score)
            )
        )

        # -------------------------
        # Skill score
        # -------------------------

        job_skills = parse_skills(
            job.skills
        )

        matched_skills = sorted(
            candidate_skills & job_skills
        )

        missing_skills = sorted(
            job_skills - candidate_skills
        )

        if job_skills:
            skill_score = (
                len(matched_skills)
                / len(job_skills)
            )
        else:
            skill_score = 0.0

        # -------------------------
        # Preferred role score
        # -------------------------

        role_score = calculate_role_score(
            candidate.preferred_role,
            job
        )

        # -------------------------
        # Location score
        # -------------------------

        preferred_location = (
            candidate.preferred_location or ""
        ).strip().lower()

        job_location = (
            job.location or ""
        ).strip().lower()

        if (
            not preferred_location
            or preferred_location == "any"
            or preferred_location == job_location
            or job_location == "remote"
        ):
            location_score = 1.0

        else:
            location_score = 0.0

        # -------------------------
        # Final hybrid ranking
        # -------------------------

        final_score = (
            semantic_score * 0.45
            + skill_score * 0.30
            + role_score * 0.15
            + location_score * 0.10
        )

        explanation = build_explanation(
            job=job,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            semantic_score=semantic_score,
            role_score=role_score
        )

        recommendations.append({
            "job_id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,

            "semantic_score": round(
                semantic_score * 100,
                2
            ),

            "skills_score": round(
                skill_score * 100,
                2
            ),

            "role_score": round(
                role_score * 100,
                2
            ),

            "location_score": round(
                location_score * 100,
                2
            ),

            "match_score": round(
                final_score * 100,
                2
            ),

            "matched_skills": matched_skills,
            "missing_skills": missing_skills,

            "explanation": explanation
        })

    # 6. Final ranking
    recommendations.sort(
        key=lambda item: item["match_score"],
        reverse=True
    )

    return recommendations[:limit]