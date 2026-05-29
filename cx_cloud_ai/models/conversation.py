from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class ConversationSummary:
    short_summary: str
    intent: str
    sentiment: str
    action_items: List[str] = field(default_factory=list)
    escalation_risk: str = "low"
    compliance_flags: List[str] = field(default_factory=list)
