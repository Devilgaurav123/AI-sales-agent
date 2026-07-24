"""
Memory Agent — manages conversation memory for a single call/session and
extracts structured facts as the conversation progresses.

Scope note: this agent currently manages *in-session* memory only, working
off the ConversationTurn list the Orchestrator passes in via AgentContext.
Cross-call persistent memory (e.g. "we called this lead last month, here's
what they said") will be added once the Leads module exists to give
memory records a stable customer/lead to attach to.

No external API is required — fact extraction is rule-based
(keyword/regex patterns), not LLM-based, so this agent works even with
zero LLM credits.
"""
from __future__ import annotations

import re

from app.agents.base import AgentContext, AgentResponse, BaseAgent, ConversationRole, ConversationTurn

_MAX_FULL_TURNS = 12  # keep the last N turns verbatim; summarize anything older

_PAIN_POINT_PATTERNS: list[tuple[str, str]] = [
    ("slow_performance", r"\b(slow|slowness|delay|delayed|lag(?:ging)?)\b"),
    ("high_cost", r"\b(expensive|costly|too much|overpriced)\b"),
    ("usability_issues", r"\b(difficult|hard to use|complicated|confusing)\b"),
    ("manual_process", r"\b(manual|manually|paperwork|spreadsheet)\b"),
    ("reliability_issues", r"\b(downtime|down time|crash(?:es|ing)?|bug(?:s|gy)?)\b"),
    ("poor_support", r"\b(support|customer service) (is|was) (bad|poor|slow)\b"),
]

_INDUSTRY_HINTS: dict[str, list[str]] = {
    "logistics": ["logistics", "shipping", "freight", "delivery", "fleet"],
    "retail": ["retail", "store", "shop", "e-commerce", "ecommerce"],
    "healthcare": ["hospital", "clinic", "healthcare", "patients"],
    "manufacturing": ["factory", "manufacturing", "production line", "plant"],
    "finance": ["bank", "finance", "accounting", "fintech"],
    "real_estate": ["real estate", "property", "realtor"],
    "education": ["school", "college", "university", "education", "edtech"],
}


class MemoryAgent(BaseAgent):
    """Not customer-facing: `run()` returns an AgentResponse whose
    `metadata` carries the structured memory the Orchestrator hands to
    other agents (Sales Agent, Lead Qualification Agent). `message` is
    left empty since this agent never speaks to the customer directly."""

    async def run(self, context: AgentContext) -> AgentResponse:
        summary = self.summarize_history(context.conversation_history)
        facts = self.extract_facts(self._full_transcript_text(context))

        return AgentResponse(
            message="",
            requires_escalation=False,
            metadata={
                "summary": summary,
                "extracted_facts": facts,
                "turn_count": len(context.conversation_history),
            },
        )

    def summarize_history(self, history: list[ConversationTurn]) -> str:
        """Keeps the most recent turns verbatim and compresses anything
        older into a one-line count, so long calls don't blow up the LLM
        context window on every single turn."""
        if len(history) <= _MAX_FULL_TURNS:
            return self._render_turns(history)

        older = history[: len(history) - _MAX_FULL_TURNS]
        recent = history[len(history) - _MAX_FULL_TURNS :]

        older_customer_turns = sum(1 for turn in older if turn.role == ConversationRole.CUSTOMER)
        older_ai_turns = len(older) - older_customer_turns
        summary_line = (
            f"[Earlier in this call: {older_customer_turns} customer message(s) and "
            f"{older_ai_turns} AI reply(ies) exchanged before the turns below.]"
        )
        return summary_line + "\n" + self._render_turns(recent)

    def extract_facts(self, text: str) -> dict:
        lowered = text.lower()
        return {
            "pain_points": self._match_patterns(lowered),
            "industry_guess": self._guess_industry(lowered),
        }

    @staticmethod
    def _render_turns(history: list[ConversationTurn]) -> str:
        lines = []
        for turn in history:
            speaker = "AI" if turn.role == ConversationRole.AI else "Customer"
            lines.append(f"{speaker}: {turn.content}")
        return "\n".join(lines)

    @staticmethod
    def _full_transcript_text(context: AgentContext) -> str:
        turns_text = " ".join(turn.content for turn in context.conversation_history)
        return f"{turns_text} {context.customer_message}".strip()

    @staticmethod
    def _match_patterns(lowered_text: str) -> list[str]:
        return [label for label, pattern in _PAIN_POINT_PATTERNS if re.search(pattern, lowered_text)]

    @staticmethod
    def _guess_industry(lowered_text: str) -> str | None:
        for industry, keywords in _INDUSTRY_HINTS.items():
            if any(keyword in lowered_text for keyword in keywords):
                return industry
        return None