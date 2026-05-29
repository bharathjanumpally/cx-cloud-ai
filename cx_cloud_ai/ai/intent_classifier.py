from __future__ import annotations

from typing import Dict, Optional


class IntentClassifier:
    """Small keyword classifier used by demos and tests.

    Production users can replace this with their model provider of choice.
    """

    def __init__(self, labels: Optional[Dict[str, str]] = None) -> None:
        self.labels = labels or {
            "refund": "refund_request",
            "charged": "billing_issue",
            "billing": "billing_issue",
            "password": "account_access",
            "login": "account_access",
            "cancel": "cancellation",
        }

    def classify(self, text: str) -> str:
        normalized = text.lower()
        for keyword, intent in self.labels.items():
            if keyword in normalized:
                return intent
        return "general_support"
