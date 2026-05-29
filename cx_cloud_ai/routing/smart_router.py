from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class RoutingRule:
    route_to: str
    channel: Optional[str] = None
    intent: Optional[str] = None
    priority: Optional[str] = None
    customer_tier: Optional[str] = None
    sentiment: Optional[str] = None
    weight: int = 100

    def matches(self, request: Dict[str, Any]) -> bool:
        for field_name in ("channel", "intent", "priority", "customer_tier", "sentiment"):
            expected = getattr(self, field_name)
            if expected is not None and request.get(field_name) != expected:
                return False
        return True

    def specificity(self) -> int:
        return sum(
            getattr(self, field_name) is not None
            for field_name in ("channel", "intent", "priority", "customer_tier", "sentiment")
        )


@dataclass(frozen=True)
class RouteDecision:
    queue: str
    rule: Optional[RoutingRule]
    reason: str
    confidence: float
    metadata: Dict[str, Any] = field(default_factory=dict)


class SmartRouter:
    """Intent-aware routing for multi-channel customer service requests."""

    def __init__(self, default_queue: str = "general_support_queue") -> None:
        self.default_queue = default_queue
        self._rules: List[RoutingRule] = []

    @property
    def rules(self) -> List[RoutingRule]:
        return list(self._rules)

    def add_rule(
        self,
        *,
        route_to: str,
        channel: Optional[str] = None,
        intent: Optional[str] = None,
        priority: Optional[str] = None,
        customer_tier: Optional[str] = None,
        sentiment: Optional[str] = None,
        weight: int = 100,
    ) -> RoutingRule:
        rule = RoutingRule(
            route_to=route_to,
            channel=channel,
            intent=intent,
            priority=priority,
            customer_tier=customer_tier,
            sentiment=sentiment,
            weight=weight,
        )
        self._rules.append(rule)
        return rule

    def route(self, request: Dict[str, Any]) -> RouteDecision:
        matches = [rule for rule in self._rules if rule.matches(request)]
        if not matches:
            return RouteDecision(
                queue=self.default_queue,
                rule=None,
                reason="No routing rule matched; using default queue.",
                confidence=0.2,
            )

        best = max(matches, key=lambda rule: (rule.specificity(), rule.weight))
        confidence = min(0.99, 0.45 + best.specificity() * 0.1 + best.weight / 1000)
        return RouteDecision(
            queue=best.route_to,
            rule=best,
            reason="Matched highest-specificity routing rule.",
            confidence=round(confidence, 2),
            metadata={"matched_rules": len(matches)},
        )
