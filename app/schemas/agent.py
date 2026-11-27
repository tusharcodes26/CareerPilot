from pydantic import BaseModel, Field


class AgentChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000
    )

    session_id: str = Field(
        default="default"
    )

    candidate_id: int = Field(
        default=1,
        ge=1
    )


class AgentChatResponse(BaseModel):
    session_id: str
    response: str