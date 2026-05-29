from __future__ import annotations

from typing import Iterable, List, Optional, Protocol

from cx_cloud_ai.ai.intent_classifier import IntentClassifier
from cx_cloud_ai.models import ConversationSummary


class SummaryProvider(Protocol):
    def summarize(self, messages: Iterable[str]) -> ConversationSummary:
        ...


class ConversationSummarizer:
    """Conversation summarization facade with a deterministic local fallback."""

    def __init__(self, provider: Optional[SummaryProvider] = None) -> None:
        self.provider = provider
        self.intent_classifier = IntentClassifier()

    def summarize(self, messages: Iterable[str]) -> ConversationSummary:
        if self.provider is not None:
            return self.provider.summarize(messages)

        lines = [message.strip() for message in messages if message.strip()]
        combined = " ".join(lines)
        intent = self.intent_classifier.classify(combined)
        sentiment = self._infer_sentiment(combined)
        escalation_risk = self._infer_escalation_risk(combined, sentiment)
        action_items = self._extract_action_items(lines, intent)
        compliance_flags = self._detect_compliance_flags(combined)
        short_summary = self._short_summary(lines, intent)

        return ConversationSummary(
            short_summary=short_summary,
            intent=intent,
            sentiment=sentiment,
            action_items=action_items,
            escalation_risk=escalation_risk,
            compliance_flags=compliance_flags,
        )

    def _short_summary(self, lines: List[str], intent: str) -> str:
        if not lines:
            return "No conversation content provided."
        first_customer_line = next((line for line in lines if line.lower().startswith("customer:")), lines[0])
        return f"{first_customer_line} Intent classified as {intent}."

    def _infer_sentiment(self, text: str) -> str:
        lowered = text.lower()
        if any(word in lowered for word in ("angry", "urgent", "frustrated", "terrible", "charged twice")):
            return "negative"
        if any(word in lowered for word in ("thanks", "great", "resolved", "helpful")):
            return "positive"
        return "neutral"

    def _infer_escalation_risk(self, text: str, sentiment: str) -> str:
        lowered = text.lower()
        if "urgent" in lowered or "manager" in lowered or sentiment == "negative":
            return "medium"
        return "low"

    def _extract_action_items(self, lines: List[str], intent: str) -> List[str]:
        if intent == "billing_issue":
            return ["Review recent billing transactions.", "Confirm refund or correction path."]
        if intent == "account_access":
            return ["Verify customer identity.", "Start account recovery workflow."]
        if intent == "refund_request":
            return ["Check refund eligibility.", "Share expected resolution timeline."]
        if lines:
            return ["Review customer context and respond."]
        return []

    def _detect_compliance_flags(self, text: str) -> List[str]:
        lowered = text.lower()
        flags = []
        if any(token in lowered for token in ("ssn", "social security", "credit card")):
            flags.append("possible_sensitive_data")
        if "recording" in lowered or "consent" in lowered:
            flags.append("consent_review")
        return flags
