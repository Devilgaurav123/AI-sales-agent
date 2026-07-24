"""
Sales Agent — the core "20-year experienced salesperson" persona.
Owns exactly one responsibility: given the conversation so far and the
customer's latest message, produce the next natural, non-scripted reply.

It does NOT decide when to call the Knowledge Agent, Voice Agent, or
Meeting Scheduler Agent — that coordination is the Orchestrator's job.
This agent only flags `requires_escalation` on its response when the
customer's message touches a restricted topic, so the Orchestrator knows
to hand off to the Meeting Scheduler Agent.
"""
from anthropic import AsyncAnthropic

from app.agents.base import AgentContext, AgentResponse, BaseAgent, ConversationRole
from app.agents.prompts import SENSITIVE_TOPIC_KEYWORDS, build_sales_system_prompt
from app.config.settings import settings
from app.core.logger import logger

_FALLBACK_MESSAGE = (
    "Sorry, I'm having a little trouble on my end right now — let me have "
    "one of our team follow up with you shortly instead."
)


class SalesAgent(BaseAgent):
    def __init__(self, ai_name: str = "Alex") -> None:
        self.ai_name = ai_name
        self._client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def run(self, context: AgentContext) -> AgentResponse:
        escalation_reason = self._detect_sensitive_topic(context.customer_message)
        if escalation_reason:
            return self._escalation_response(escalation_reason)

        try:
            reply_text = await self._generate_reply(context)
        except Exception as exc:  # noqa: BLE001 - external API call must never crash the call flow
            logger.error(f"SalesAgent LLM call failed: {exc}")
            return AgentResponse(message=_FALLBACK_MESSAGE, requires_escalation=False)

        return AgentResponse(message=reply_text, requires_escalation=False)

    async def _generate_reply(self, context: AgentContext) -> str:
        system_prompt = build_sales_system_prompt(
            company_name=context.metadata.get("company_name", "our company"),
            ai_name=self.ai_name,
        )
        messages = self._build_messages(context)

        response = await self._client.messages.create(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=settings.LLM_MAX_TOKENS,
            temperature=settings.LLM_TEMPERATURE,
            system=system_prompt,
            messages=messages,
        )
        return "".join(block.text for block in response.content if block.type == "text").strip()

    @staticmethod
    def _build_messages(context: AgentContext) -> list[dict]:
        messages: list[dict] = []
        for turn in context.conversation_history:
            role = "assistant" if turn.role == ConversationRole.AI else "user"
            messages.append({"role": role, "content": turn.content})
        messages.append({"role": "user", "content": context.customer_message})
        return messages

    @staticmethod
    def _detect_sensitive_topic(message: str) -> str | None:
        lowered = message.lower()
        for keyword in SENSITIVE_TOPIC_KEYWORDS:
            if keyword in lowered:
                return keyword
        return None

    @staticmethod
    def _escalation_response(matched_keyword: str) -> AgentResponse:
        message = (
            "That's an important topic, and I want to make sure you get "
            "accurate information rather than a guess from me. I'll set up "
            "a call with one of our consultants who can walk you through it "
            "properly — does that work for you?"
        )
        return AgentResponse(
            message=message,
            requires_escalation=True,
            escalation_reason=f"Customer asked about a restricted topic (matched: '{matched_keyword}')",
        )