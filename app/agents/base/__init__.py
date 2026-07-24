"""
Shared types and the BaseAgent contract that every specialized agent
(Sales, Voice, Knowledge, Lead Qualification, Memory, ...) implements.
Keeping these here means no agent invents its own version of "what a
conversation turn looks like" — one shared vocabulary, enforced by the
Orchestrator when it wires agents together.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class ConversationRole(str, Enum):
    AI = "ai"
    CUSTOMER = "customer"


@dataclass
class ConversationTurn:
    role: ConversationRole
    content: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class AgentContext:
    """Everything an agent needs to do its job for a single turn.
    The Orchestrator builds this once per turn and passes it to
    whichever agent(s) need to run."""

    company_id: uuid.UUID
    lead_id: uuid.UUID | None
    customer_name: str | None
    customer_message: str
    conversation_history: list[ConversationTurn] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


@dataclass
class AgentResponse:
    """Uniform output shape every agent returns, so the Orchestrator can
    handle any agent's result the same way."""

    message: str
    requires_escalation: bool = False
    escalation_reason: str | None = None
    metadata: dict = field(default_factory=dict)


class BaseAgent(ABC):
    """Every agent implements this single method. One responsibility per
    agent; the Orchestrator is the only thing allowed to call more than
    one agent in a single turn."""

    @abstractmethod
    async def run(self, context: AgentContext) -> AgentResponse:
        raise NotImplementedError