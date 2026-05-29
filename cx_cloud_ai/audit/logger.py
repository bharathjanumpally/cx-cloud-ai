from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Union


@dataclass(frozen=True)
class AuditEvent:
    event_type: str
    decision: str
    customer_id: Optional[str] = None
    agent_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AuditLogger:
    """Audit-ready event logger with deterministic PII masking helpers."""

    EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
    PHONE_PATTERN = re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")

    def __init__(self, sink_path: Optional[Union[str, Path]] = None) -> None:
        self.sink_path = Path(sink_path) if sink_path else None
        self._events: List[AuditEvent] = []

    @property
    def events(self) -> List[AuditEvent]:
        return list(self._events)

    def log_event(
        self,
        *,
        event_type: str,
        decision: str,
        customer_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AuditEvent:
        event = AuditEvent(
            event_type=event_type,
            decision=decision,
            customer_id=self.hash_identifier(customer_id) if customer_id else None,
            agent_id=agent_id,
            metadata=self._redact_metadata(metadata or {}),
        )
        self._events.append(event)
        if self.sink_path is not None:
            self.sink_path.parent.mkdir(parents=True, exist_ok=True)
            with self.sink_path.open("a", encoding="utf-8") as sink:
                sink.write(json.dumps(asdict(event), sort_keys=True) + "\n")
        return event

    def export_report(self) -> List[Dict[str, Any]]:
        return [asdict(event) for event in self._events]

    def hash_identifier(self, value: str) -> str:
        digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
        return f"sha256:{digest}"

    def redact_text(self, value: str) -> str:
        value = self.EMAIL_PATTERN.sub("[REDACTED_EMAIL]", value)
        return self.PHONE_PATTERN.sub("[REDACTED_PHONE]", value)

    def _redact_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        redacted: Dict[str, Any] = {}
        for key, value in metadata.items():
            if isinstance(value, str):
                redacted[key] = self.redact_text(value)
            else:
                redacted[key] = value
        return redacted
