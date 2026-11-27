import traceback

from fastapi import APIRouter, HTTPException

from app.agents.career_agent import career_agent
from app.schemas.agent import (
    AgentChatRequest,
    AgentChatResponse,
)

router = APIRouter(
    prefix="/agent",
    tags=["AI Career Agent"],
)


def extract_text(content) -> str:
    """
    Convert LangChain/Gemini message content
    into plain text for the frontend.
    """

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for item in content:
            if isinstance(item, dict):
                text = item.get("text")

                if text:
                    text_parts.append(text)

            elif isinstance(item, str):
                text_parts.append(item)

        return "\n".join(text_parts)

    return str(content)


@router.post(
    "/chat",
    response_model=AgentChatResponse,
)
def chat_with_agent(
    request: AgentChatRequest,
):
    try:
        config = {
            "configurable": {
                "thread_id": request.session_id
            }
        }

        agent_message = f"""
The authenticated CareerPilot candidate ID for this
conversation is {request.candidate_id}.

Treat this candidate as the current user.

When the user says "me", "my profile", "my skills",
"my recommendations", or similar phrases, use
candidate_id={request.candidate_id} automatically.

Do not ask the user for their candidate ID.

User message:
{request.message}
"""


        result = career_agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": agent_message,
            }
        ]
    },
    config=config,
)

        messages = result.get("messages", [])

        if not messages:
            raise ValueError(
                "Agent returned no messages"
            )

        final_message = messages[-1]

        response_text = extract_text(
            final_message.content
        )

        return AgentChatResponse(
            session_id=request.session_id,
            response=response_text,
        )

    except Exception as exc:
        print("\n===== CAREER AGENT ERROR =====")
        traceback.print_exc()
        print("==============================\n")

        raise HTTPException(
            status_code=500,
            detail=f"{type(exc).__name__}: {exc}",
        )