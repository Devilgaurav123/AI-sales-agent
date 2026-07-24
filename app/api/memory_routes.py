"""
Playground endpoint for exercising the Memory Agent directly via Swagger.
Same rules as every other route: requires a valid access token, and the
company context always comes from the authenticated user, never the body.
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.agents.base import AgentContext, ConversationTurn
from app.agents.memory.memory_agent import MemoryAgent
from app.api.routes import AgentTestRequest
from app.modules.auth.model import User
from app.modules.auth.security import get_current_user

router = APIRouter(prefix="/playground", tags=["Playground (dev/testing only)"])

_memory_agent = MemoryAgent()


class MemoryAgentTestResponse(BaseModel):
    summary: str
    extracted_facts: dict
    turn_count: int


@router.post("/memory-agent", response_model=MemoryAgentTestResponse)
async def test_memory_agent(
    payload: AgentTestRequest,
    current_user: User = Depends(get_current_user),
) -> MemoryAgentTestResponse:
    context = AgentContext(
        company_id=current_user.company_id,
        lead_id=None,
        customer_name=None,
        customer_message=payload.message,
        conversation_history=[
            ConversationTurn(role=turn.role, content=turn.content) for turn in payload.history
        ],
        metadata={"company_name": payload.company_name},
    )
    response = await _memory_agent.run(context)
    return MemoryAgentTestResponse(
        summary=response.metadata["summary"],
        extracted_facts=response.metadata["extracted_facts"],
        turn_count=response.metadata["turn_count"],
    )