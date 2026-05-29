from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class CustomerRequest:
    """A normalized request from voice, chat, email, or ticket channels."""

    channel: str
    customer_id: str
    message: str
    intent: Optional[str] = None
    customer_tier: str = "standard"
    sentiment: Optional[str] = None
    priority: str = "normal"
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_routing_payload(self) -> Dict[str, Any]:
        payload = {
            "channel": self.channel,
            "customer_id": self.customer_id,
            "intent": self.intent,
            "customer_tier": self.customer_tier,
            "sentiment": self.sentiment,
            "priority": self.priority,
        }
        payload.update(self.metadata)
        return payload
