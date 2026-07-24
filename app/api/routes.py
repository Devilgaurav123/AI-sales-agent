"""
Lightweight test/playground endpoints for exercising agents directly via
Swagger, without needing a live phone call. Protected the same way every
other route in this app is — a valid access token is required, and the
company context always comes from the authenticated user, never from the
request body, so no one can probe another company's agent behavior or data.

AgentTestRequest and build_agent_context are shared here and reused by
other playground route files (e.g. memory_routes.py) so every agent test
endpoint accepts the exact same request shape and builds AgentContext the
exact same way.
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.agents.base import AgentContext, ConversationRole, ConversationTurn
from app.agents.sales.sales_agent import SalesAgent
from app.modules.auth.model import User
from app.modules.auth.security import get_current_user

router = APIRouter(prefix="/playground", tags=["Playground (dev/testing only)"])

_sales_agent = SalesAgent()


class ConversationTurnPayload(BaseModel):
    role: ConversationRole
    content: str


class AgentTestRequest(BaseModel):
    """Shared request shape for every playground agent-test endpoint
    (Sales Agent, Memory Agent, and future agents)."""

    message: str = Field(min_length=1, description="What the 'customer' says")
    company_name: str = "our company"
    history: list[ConversationTurnPayload] = Field(
        default_factory=list, description="Prior turns, oldest first"
    )


class SalesAgentTestResponse(BaseModel):
    reply: str
    requires_escalation: bool
    escalation_reason: str | None = None


def build_agent_context(payload: AgentTestRequest, current_user: User) -> AgentContext:
    """Shared helper so every playground route builds AgentContext the
    same way — company_id always comes from the authenticated user, never
    from the request body."""
    return AgentContext(
        company_id=current_user.company_id,
        lead_id=None,
        customer_name=None,
        customer_message=payload.message,
        conversation_history=[
            ConversationTurn(role=turn.role, content=turn.content) for turn in payload.history
        ],
        metadata={"company_name": payload.company_name},
    )


@router.post("/sales-agent", response_model=SalesAgentTestResponse)
async def test_sales_agent(
    payload: AgentTestRequest,
    current_user: User = Depends(get_current_user),
) -> SalesAgentTestResponse:
    context = build_agent_context(payload, current_user)
    response = await _sales_agent.run(context)
    return SalesAgentTestResponse(
        reply=response.message,
        requires_escalation=response.requires_escalation,
        escalation_reason=response.escalation_reason,
    )